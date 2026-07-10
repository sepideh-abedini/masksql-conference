import re
from typing import Optional

from rapidfuzz.distance import Levenshtein
from sentence_transformers import SentenceTransformer, util
from sqlglot import parse
from sqlglot import parse_one
from sqlglot.expressions import Identifier
from loguru import logger

from src.conf.expr_conf_tpl import ExperimentConfig
from src.db.find_rel_col import find_related_column, is_rel_expr_exact
from src.db.sqlite_facade import SqliteFacade
from src.pipeline.stage import PipelineStage, StateUpdate, requires, provides
from src.store.dp_repo import Datapoint
from sqlglot import exp


def closest(s: str, choices: list[str]) -> Optional[str]:
    best = min(choices, key=lambda c: Levenshtein.distance(s, c))
    dist = Levenshtein.distance(s, best)
    if dist < 3:
        return best
    return None


def ngrams(text: str, max_n: int = 3) -> list[str]:
    words = text.split()
    return [
        " ".join(words[i:i + n])
        for n in range(1, max_n + 1)
        for i in range(len(words) - n + 1)
    ]


def find_str_exact(text: str, s: str) -> Optional[str]:
    result = re.findall(
        rf'(?<!\w){re.escape(s)}(?!\w)',
        text,
        flags=re.IGNORECASE
    )
    if len(result) == 0:
        return None
    return result[-1]


class StrMatcher:
    def __init__(self):
        self.model = SentenceTransformer('all-MiniLM-L6-v2')

    def best_idx(self, s: str, candidates: list[str]) -> int:
        target_emb = self.model.encode(s)
        options_emb = self.model.encode(candidates)

        scores = util.cos_sim(target_emb, options_emb)[0]
        best_idx = scores.argmax()
        return int(best_idx)

    def get_best_match_in_str(self, text: str, target: str) -> str:
        match = find_str_exact(text, target)
        if match is not None:
            return match
        ngrams_s = ngrams(text)
        match = closest(target, ngrams_s)
        if match is not None:
            return match
        best_idx = self.best_idx(target, ngrams_s)
        return ngrams_s[best_idx]


@requires({'repair_sql'})
@provides({'repair_sql'})
class FixLiterals(PipelineStage):
    def __init__(self, conf: ExperimentConfig):
        super().__init__(conf)
        self.dbf = SqliteFacade(conf.database_dir)
        self.str_matcher = StrMatcher()

    async def _process_internal_single(self, d: Datapoint) -> StateUpdate:
        row = d.state
        question = d.input.question
        db_id = d.input.db_id
        repair_sql = row.repair_sql
        evidence = d.input.evidence
        pre = repair_sql
        repair_sql = fix_literals_in_sql(self.dbf, db_id, question, repair_sql, evidence)
        post = repair_sql
        if pre == post:
            logger.info(f"Fixed literals:\n{pre}\n{post}")
        return {
            'repair_sql': repair_sql,
        }


def is_date(s: str) -> bool:
    try:
        parse(s)
        return True
    except (ValueError, TypeError):
        return False


def is_num(s: str) -> bool:
    try:
        float(s)
        return True
    except (ValueError, TypeError):
        return False


str_matcher = StrMatcher()


def replace_with_similar_db_value(dbf: SqliteFacade, alias_to_table: dict[str, str], db_id: str,
                                  literal_node: exp.Literal):
    literal = literal_node.name
    rel_col = find_related_column(literal_node)
    # if isinstance(rel_col.this, Identifier):
    #     rel_col = rel_col.parent
    col_name = rel_col.this
    if isinstance(col_name, Identifier):
        col_name = col_name.name
    if not hasattr(rel_col, "table"):
        return literal_node
    table = rel_col.table
    if table in alias_to_table:
        table = alias_to_table[table]
    vals = dbf.get_values_in_column(db_id, table, col_name, -1)
    if len(vals) == 0:
        logger.debug(f"No values in column {col_name}")
        return literal_node
    vals = list(map(lambda x: str(x), vals))
    if literal not in vals:
        best_idx = str_matcher.best_idx(literal, vals)
        best_match = vals[best_idx]
        literal_node.set("this", best_match)
        logger.info("Replacing literal from DB: " + literal + " -> " + literal_node.this + "")

    return literal_node


def replace_with_similar_question_value(literal_node: exp.Literal, question, evidence, str_matcher: StrMatcher):
    literal_val = literal_node.this
    match = None
    if evidence.strip() != "":
        match = str_matcher.get_best_match_in_str(evidence, literal_val)
    if match is None:
        match = str_matcher.get_best_match_in_str(question, literal_val)
    if match is not None and match != literal_val:
        literal_node.set('this', match)
        logger.info(f"Replacing literal from question: " + literal_val + " -> " + literal_node.this + "")
    return literal_node


def fix_literals_in_sql(dbf: SqliteFacade, db_id, question, sql, evidence):
    try:
        ast = parse_one(sql, read="tsql")
        tabs = list(ast.find_all(exp.Table))
        alias_to_table = dict()
        for t in tabs:
            if t.alias:
                alias_to_table[t.alias] = t.name

        literal_nodes = ast.find_all(exp.Literal)
        for literal_node in literal_nodes:
            literal = literal_node.name
            if isinstance(literal_node.find_ancestor(exp.Limit), exp.Limit):
                continue
            if "%" in literal:
                continue
            should_match_db = False
            if is_rel_expr_exact(literal_node):
                should_match_db = True
            else:
                if not is_date(literal) and not is_num(literal):
                    should_match_db = True
            if should_match_db:
                literal_node = replace_with_similar_db_value(dbf, alias_to_table, db_id, literal_node)
            else:
                literal_node = replace_with_similar_question_value(literal_node, question, evidence, str_matcher)
        pred_sql = ast.sql(dialect="sqlite")
        return pred_sql
    except Exception as e:
        logger.error(f"Failed to fix literals:\nDBID:{db_id}\nSQL: {sql}\nQuestion: {question}" + str(e))
        return sql
