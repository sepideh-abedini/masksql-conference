from src.conf.expr_conf_tpl import ExperimentConfig
from src.pipeline.pipes.llm.prompt_stage import PromptStage
from src.prompts.repair_symbolic_sql_prompt import REPAIR_SYMBOLIC_SQL_PROMPT
from src.store.dp_repo import Datapoint
from src.utils.llm_util import extract_sql


class RepairSymbolicSQL(PromptStage):
    def __init__(self, conf: ExperimentConfig):
        super().__init__(conf, "symbolic", conf.models.sql_gen)

    def _process_output(self, dp: Datapoint, output: str):
        sql = extract_sql(output)
        return {
            "repaired_sql": sql
        }

    def _get_prompt(self, dp: Datapoint) -> str:
        row = dp.state
        symbolic_question = row['symbolic']['question']
        symbolic_schema = row['symbolic']['schema']
        symbolic_sql = row['symbolic']['sql']
        return REPAIR_SYMBOLIC_SQL_PROMPT.format(question=symbolic_question, schema=symbolic_schema,
                                                 sql=symbolic_sql)
