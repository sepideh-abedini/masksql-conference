from src.conf.expr_conf_tpl import ExperimentConfig
from src.pipeline.pipes.experimental.direct_sql_gen_prompt import DIRECT_SQL_GEN_PROMPT
from src.prompts.workshop.gen_sym_sql_workshop_prompt import MASKED_GEN_SQL_PROMPT_WORKSHOP
from src.pipeline.pipes.llm.prompt_stage import PromptStage
from src.pipeline.stage import requires, provides

from src.store.dp_repo import Datapoint
from src.utils.llm_util import extract_sql


# @requires({'symbolic_question', 'symbolic_schema'})
@requires({'db_schema'})
@provides({'concrete_sql'})
class MaskedSlmSqlGen(PromptStage):
    def __init__(self, conf: ExperimentConfig):
        super().__init__(conf, conf.models.linking)

    def _process_output(self, dp: Datapoint, output: str):
        sql = extract_sql(output)
        if sql is None:
            raise RuntimeError(f"Failed to extract sql from: {output}")
        return sql

    def _get_prompt(self, dp: Datapoint) -> str:
        row = dp.state
        question = dp.input.question
        schema = row.db_schema
        # symbolic_question = row.symbolic_question
        # symbolic_schema = row.symbolic_schema
        return DIRECT_SQL_GEN_PROMPT.format(question=question, schema=schema)
