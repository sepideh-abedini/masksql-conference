from src.conf.expr_conf_tpl import ExperimentConfig
from src.pipeline.pipes.experimental.masked_sql_gen_prompt_explain import MASKED_GEN_SQL_EXPLAIN_PROMPT
from src.pipeline.pipes.experimental.masked_sql_gen_prompt_explain_extra import MASKED_GEN_SQL_EXPLAIN_PROMPT_EXTRA
from src.pipeline.pipes.experimental.masked_sql_gen_with_local_prompt_explain import \
    MASKED_GEN_SQL_WITH_LOCAL_EXPLAIN_PROMPT
from src.pipeline.pipes.experimental.tmp_llm_gen import extract_code_block
from src.pipeline.pipes.llm.prompt_stage import PromptStage
from src.pipeline.stage import requires, provides

from src.store.dp_repo import Datapoint
from loguru import logger


@requires({'symbolic_question', 'symbolic_schema'})
@provides({'symbolic_sql_instructions'})
class GenerateSymbolicInstructionsExtra(PromptStage):
    def __init__(self, conf: ExperimentConfig):
        super().__init__(conf, conf.models.sql_gen)

    def _process_output(self, dp: Datapoint, output: str):
        instructions = extract_code_block(output)
        if instructions is None:
            logger.error(f"Failed to extract instructions from: {output}")
            return ""
            # raise RuntimeError(f"Failed to extract instructions from: {output}")
        return instructions

    def _get_prompt(self, dp: Datapoint) -> str:
        row = dp.state
        symbolic_question = row.symbolic_question
        symbolic_schema = row.symbolic_schema
        join_hint = row.symbolic_join_hint
        # symbolic_local_sql = row.symbolic_local_sql
        symbolic_local_sql = ""
        return MASKED_GEN_SQL_EXPLAIN_PROMPT_EXTRA.format(question=symbolic_question, schema=symbolic_schema,
                                                          join_hint=join_hint)
