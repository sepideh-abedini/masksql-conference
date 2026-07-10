import re

import sqlglot
from sqlglot import exp
from sqlglot import parse_one
from src.conf.expr_conf_tpl import ExperimentConfig
from src.db.parser import normalize_identifier, fix_inconsistent_column_names
from src.db.sqlite_facade import SqliteFacade
from src.pipeline.pipes.experimental.construct_sql_prompt import CONSTRUCT_SQL_PROMPT
from src.pipeline.pipes.experimental.construct_sql_prompt_v2 import CONSTRUCT_SQL_PROMPT_V2
from src.pipeline.pipes.experimental.construct_sql_prompt_v2_extra import CONSTRUCT_SQL_PROMPT_V2_EXTRA
from src.pipeline.pipes.llm.prompt_stage import PromptStage
from src.pipeline.stage import requires, provides
from src.store.dp_repo import Datapoint
from src.utils.llm_util import extract_sql

from loguru import logger


@requires({'db_schema', 'sql_instructions'})
@provides({'concrete_sql'})
class ConstructSqlExtra(PromptStage):
    def __init__(self, conf: ExperimentConfig):
        super().__init__(conf, conf.models.linking)
        self.dbf = SqliteFacade(conf.database_dir)

    def post_process(self, dp: Datapoint, sql: str):
        sql = fix_inconsistent_column_names(sql, dp.state.schema_items)
        # sql = sqlglot.transpile(sql, read="tsql", write="sqlite")[0]
        return sql

    def _process_output(self, dp: Datapoint, output: str):
        sql = extract_sql(output)
        try:
            sql = self.post_process(dp, sql)
        except Exception as e:
            logger.error(f"Failed to post process sql in construct: {sql}, error: {e}")
        return sql

    def _get_prompt(self, dp: Datapoint):
        row = dp.state
        question = dp.input.question
        schema = row.db_schema
        instructions = row.sql_instructions
        join_hint = row.unmasked_tmp_llm_output
        prompt = CONSTRUCT_SQL_PROMPT_V2_EXTRA.format(question=question, schema=schema, instructions=instructions,
                                                      join_hint=join_hint)
        return prompt


def is_result_empty(result) -> bool:
    if result is None:
        return True
    if isinstance(result, (list, tuple)) and len(result) == 0:
        return True
    if isinstance(result, (list, tuple)) and len(result) == 1:
        first = result[0]
        if first in (None, [], (), [None], (None,), [0], (0,)):
            return True
    return False


def extract_num(text):
    match = re.search(r"\b\d+\b", text)
    if match:
        value = int(match.group())
        return value
    return None
