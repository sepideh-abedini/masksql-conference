from src.conf.expr_conf_tpl import ExperimentConfig
from src.pipeline.pipes.experimental.masked_sql_gen_with_local_prompt import MASKED_GEN_SQL_WITH_LOCAL_PROMPT
from src.pipeline.pipes.llm.prompt_stage import PromptStage
from src.pipeline.stage import requires, provides
from src.prompts.masked_sql_gen_prompt import MASKED_GEN_SQL_PROMPT

from src.store.dp_repo import Datapoint
from src.utils.llm_util import extract_sql


@requires({'symbolic_question', 'symbolic_schema'})
@provides({'symbolic_sql_instructions'})
class GenerateSymbolicSqlWithLocal(PromptStage):
    def __init__(self, conf: ExperimentConfig):
        super().__init__(conf, conf.models.sql_gen)

    def _process_output(self, dp: Datapoint, output: str):
        masked_sql = extract_sql(output)
        return masked_sql

    def _get_prompt(self, dp: Datapoint) -> str:
        row = dp.state
        symbolic_question = row.symbolic_question
        symbolic_schema = row.symbolic_schema
        local_sql = row.local_sql
        return MASKED_GEN_SQL_WITH_LOCAL_PROMPT.format(question=symbolic_question, schema=symbolic_schema,
                                                       local_sql=local_sql)
