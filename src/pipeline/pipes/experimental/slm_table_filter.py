from src.conf.expr_conf_tpl import ExperimentConfig
from src.db.schema_repo import DatabaseSchema
from src.pipeline.pipes.experimental.masked_sql_gen_prompt_explain import MASKED_GEN_SQL_EXPLAIN_PROMPT
from src.pipeline.pipes.experimental.masked_sql_gen_with_local_prompt_explain import \
    MASKED_GEN_SQL_WITH_LOCAL_EXPLAIN_PROMPT
from src.pipeline.pipes.experimental.slm_table_filter_prompt import SLM_TABLE_FILTER_PROMPT
from src.pipeline.pipes.experimental.tmp_llm_gen_prompt import TMP_LLM_GEN_PROMPT
from src.pipeline.pipes.llm.prompt_stage import PromptStage
from src.pipeline.stage import requires, provides, StateUpdate

from src.store.dp_repo import Datapoint

import re


def extract_code_block(text: str) -> str | None:
    m = re.search(r"```(?:\w+)?\n(.*?)```", text, re.DOTALL)
    return m.group(1) if m else None


from loguru import logger


@requires({'db_schema'})
@provides({'filtered_extra_join_tables'})
class SlmTableFilter(PromptStage):
    def __init__(self, conf: ExperimentConfig):
        super().__init__(conf, conf.models.linking)

    def _process_output(self, dp: Datapoint, output: str):
        tables = extract_code_block(output)
        schema = DatabaseSchema.from_yaml(dp.state.db_schema)
        extra_join_tables = set(dp.state.extra_join_tables)
        try:
            tables = eval(tables)
            formatted_tables = []
            for t in tables:
                t = t.strip().lower()
                if not t.startswith("[") and not t.endswith("]"):
                    t = f"[{t}]"
                if t not in schema.tables:
                    logger.error(f"Filtered table not in schema: {t}:{tables}, schema tables:{schema.tables.keys()}")
                    return None
                if t in extra_join_tables:
                    formatted_tables.append(t)
            return formatted_tables
        except Exception as e:
            logger.error(f"Failed to eval tables: {tables}, error: {e}")
            return None

    def _get_prompt(self, dp: Datapoint) -> str:
        row = dp.state
        question = dp.input.question
        schema = DatabaseSchema.from_yaml(row.db_schema)
        extra_join_tables = dp.state.extra_join_tables
        try:
            ddl = schema.to_ddl()
        except Exception as e:
            logger.error(f"Failed to get ddl for {dp.idx}, {dp.input.db_id}: {e}")
            raise e
        return SLM_TABLE_FILTER_PROMPT.format(question=question, schema=schema.to_ddl(), tables=extra_join_tables)

    async def _process_internal_single(self, d: Datapoint) -> StateUpdate:
        extra_join_tables = d.state.extra_join_tables
        if len(extra_join_tables) == 0:
            return {'filtered_extra_join_tables': []}
        return await super()._process_internal_single(d)
