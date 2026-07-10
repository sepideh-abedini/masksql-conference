from src.conf.expr_conf_tpl import ExperimentConfig
from src.pipeline.pipes.llm.prompt_stage import PromptStage
from src.pipeline.stage import requires, provides
from src.prompts.workshop.gen_sym_sql_prompt_explain import MASKED_GEN_SQL_PROMPT_EXPLAIN

from src.store.dp_repo import Datapoint
from src.utils.llm_util import extract_sql

from loguru import logger

@requires({'symbolic_question', 'symbolic_schema'})
@provides({'symbolic_sql'})
class GenerateSymbolicSql(PromptStage):
    def __init__(self, conf: ExperimentConfig):
        super().__init__(conf, conf.models.sql_gen)

    def _process_output(self, dp: Datapoint, output: str):
        masked_sql = extract_sql(output)
        if masked_sql is None:
            logger.error(f"Failed to extract sql from: {output}")
            return "SELECT 1"
        return masked_sql

    def _get_prompt(self, dp: Datapoint) -> str:
        row = dp.state
        symbolic_question = row.symbolic_question
        symbolic_schema = row.symbolic_schema
        join_hints = row.symbolic_join_hint
        return MASKED_GEN_SQL_PROMPT_EXPLAIN.format(question=symbolic_question, schema=symbolic_schema,
                                                    join_hints=join_hints)
