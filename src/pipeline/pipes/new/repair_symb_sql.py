from src.conf.expr_conf_tpl import ExperimentConfig
from src.pipeline.pipes.llm.prompt_stage import PromptStage
from src.pipeline.stage import requires, provides
from src.prompts.repair_symbolic_sql_prompt import REPAIR_SYMBOLIC_SQL_PROMPT
from src.prompts.workshop.repair_sym_sql_prompt_workshop import REPAIR_SYMBOLIC_SQL_PROMPT_WORKSHOP
from src.prompts.workshop.repair_sym_sql_prompt_workshop_explain import REPAIR_SYMBOLIC_SQL_PROMPT_WORKSHOP_EXPLAIN
from src.store.dp_repo import Datapoint
from src.utils.llm_util import extract_sql


@requires({'symbolic_question', 'symbolic_schema', 'symbolic_sql'})
@provides({'symbolic_sql_repaired'})
class RepairSymbolicSQL(PromptStage):
    def __init__(self, conf: ExperimentConfig):
        super().__init__(conf, conf.models.sql_gen)

    def _process_output(self, dp: Datapoint, output: str):
        sql = extract_sql(output)
        return sql

    def _get_prompt(self, dp: Datapoint) -> str:
        row = dp.state
        symbolic_question = row.symbolic_question
        symbolic_schema = row.symbolic_schema
        symbolic_sql = row.symbolic_sql
        return REPAIR_SYMBOLIC_SQL_PROMPT_WORKSHOP_EXPLAIN.format(question=symbolic_question, schema=symbolic_schema,
                                                          sql=symbolic_sql)
