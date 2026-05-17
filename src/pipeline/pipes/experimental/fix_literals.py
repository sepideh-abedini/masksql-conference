from typing import Dict

from loguru import logger
from sentence_transformers import SentenceTransformer, util
from sqlglot import parse_one, exp

from src.conf.expr_conf_tpl import ExperimentConfig
from src.db.find_rel_col import find_related_column
from src.db.sqlite_facade import SqliteFacade
from src.pipeline.stage import PipelineStage, StateUpdate, requires, provides
from src.store.dp_repo import Datapoint


class StrMatcher:
    def __init__(self):
        self.model = SentenceTransformer('all-MiniLM-L6-v2')

    def best_idx(self, s: str, candidates: list[str]) -> int:
        target_emb = self.model.encode(s)
        options_emb = self.model.encode(candidates)

        scores = util.cos_sim(target_emb, options_emb)[0]
        best_idx = scores.argmax()
        return int(best_idx)


@requires({'pred_sql'})
@provides({'pred_sql'})
class FixLiterals(PipelineStage):
    def __init__(self, conf: ExperimentConfig):
        super().__init__(conf)
        self.dbf = SqliteFacade(conf.database_dir)
        self.str_matcher = StrMatcher()

    async def _process_internal(self, d: Datapoint) -> StateUpdate:
        row = d.state
        db_id = d.input.db_id
        pred_sql = row.pred_sql

        try:
            ast = parse_one(pred_sql, read="tsql")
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
            pred_sql = ast.sql(dialect="sqlite")
        except Exception as e:
            logger.debug(f"Failed to match literals for {d.input.idx}: {e}")

        return {
            'pred_sql': pred_sql,
        }
