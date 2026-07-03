from src.conf.expr_conf_tpl import ExperimentConfig
from src.pipeline.pipes.llm.prompt_stage import PromptStage
from src.pipeline.stage import requires, provides
from src.prompts.workshop.masked_sql_gen import MASKED_GEN_SQL_PROMPT_WORKSHOP
from src.store.dp_repo import Datapoint
from src.utils.llm_util import extract_sql


@requires({'local_sql', 'actual_to_symbol'})
@provides({'symbolic_local_sql'})
class GenSymbolicSql(PromptStage):
    def __init__(self, conf: ExperimentConfig):
        super().__init__(conf, conf.models.sql_gen)

    def _process_output(self, row, output):
        return extract_sql(output)

    def _get_prompt(self, dp: Datapoint) -> str:
        question = dp.state.symbolic_question
        schema = dp.state.symbolic_schema
        return MASKED_GEN_SQL_PROMPT_WORKSHOP.format(question=question, schema=schema)
