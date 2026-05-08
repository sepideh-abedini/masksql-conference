from typing import Dict

from loguru import logger
from sentence_transformers import SentenceTransformer, util
from sqlglot import parse_one, exp

from src.lib.step.schema_link.sql_utils import find_related_column
from src.conf.expr_conf_tpl import ExperimentConfig
from src.pipeline.stage import PipelineStage
from src.store.dp_repo import Datapoint, State
from src.pipe.sqlite_facade import SqliteFacade


class StrMatcher:
    def __init__(self):
        self.model = SentenceTransformer('all-MiniLM-L6-v2')

    def best_idx(self, s: str, candidates: list[str]) -> int:
        target_emb = self.model.encode(s)
        options_emb = self.model.encode(candidates)

        scores = util.cos_sim(target_emb, options_emb)[0]
        best_idx = scores.argmax()
        return int(best_idx)


class FixLiterals(PipelineStage):

    def __init__(self, conf: ExperimentConfig, db_dir):
        super().__init__(conf)
        self.dbf = SqliteFacade(db_dir)
        self.str_matcher = StrMatcher()

    async def _process_internal(self, dp: Datapoint) -> State:
        row = dp.state
        db_id = row["db_id"]
        sql = row["pred_sql"]

        try:
            ast = parse_one(sql, read="tsql")
        except Exception as e:
            logger.debug(f"Failed to parse sql, {row['idx']}, {e}")
            return row

        tabs = list(ast.find_all(exp.Table))
        alias_to_table = dict()
        for t in tabs:
            if t.alias:
                alias_to_table[t.alias] = t.name

        literal_nodes = ast.find_all(exp.Literal)
        for literal_node in literal_nodes:
            literal = literal_node.name
            if literal.isdigit():  # skip nums
                continue
            if "%" in literal:  # skip wildcards
                continue
            rel_col = find_related_column(literal_node)
            if rel_col:
                # if isinstance(rel_col.this, Identifier):
                #     rel_col = rel_col.this
                col_name = rel_col.this
                if not hasattr(rel_col, "table"):
                    continue
                table = rel_col.table
                if table in alias_to_table:
                    table = alias_to_table[table]
                vals = self.dbf.get_values_in_column(db_id, table, col_name, -1)
                if len(vals) == 0:
                    logger.debug(f"No values in column {col_name}")
                    continue
                vals = list(map(lambda x: str(x), vals))
                if literal not in vals:
                    best_idx = self.str_matcher.best_idx(literal, vals)
                    best_match = vals[best_idx]
                    print(f"Replacing literal: [{row['idx']}] {table} {col_name} {literal} -> {best_match}")
                    literal_node.set("this", best_match)
        new_sql = ast.sql(dialect="sqlite")
        row["pred_sql"] = new_sql
        return row
