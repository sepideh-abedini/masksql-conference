from src.conf.expr_conf_tpl import ExperimentConfig
from src.pipeline.pipes.experimental.masked_sql_gen_prompt_explain import MASKED_GEN_SQL_EXPLAIN_PROMPT
from src.pipeline.pipes.experimental.masked_sql_gen_with_local_prompt_explain import \
    MASKED_GEN_SQL_WITH_LOCAL_EXPLAIN_PROMPT
from src.pipeline.pipes.llm.prompt_stage import PromptStage
from src.pipeline.stage import requires, provides

from src.store.dp_repo import Datapoint


@requires({'symbolic_question', 'symbolic_schema'})
@provides({'symbolic_sql_instructions'})
class GenerateSymbolicSqlWithLocalExplain(PromptStage):
    def __init__(self, conf: ExperimentConfig):
        super().__init__(conf, conf.models.sql_gen)

    def _process_output(self, dp: Datapoint, output: str):
        return output

    def _get_prompt(self, dp: Datapoint) -> str:
        row = dp.state
        symbolic_question = row.symbolic_question
        symbolic_schema = row.symbolic_schema
        # symbolic_local_sql = row.symbolic_local_sql
        symbolic_local_sql = ""
        return MASKED_GEN_SQL_EXPLAIN_PROMPT.format(question=symbolic_question, schema=symbolic_schema,
                                                    local_sql=symbolic_local_sql)
