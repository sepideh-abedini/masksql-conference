from src.conf.expr_conf_tpl import ExperimentConfig
from src.pipeline.pipes.experimental.fix_symbolic_instructions import FIX_SYMBOLIC_INSTRUCTIONS_PROMPT
from src.pipeline.pipes.experimental.masked_sql_gen_prompt_explain import MASKED_GEN_SQL_EXPLAIN_PROMPT
from src.pipeline.pipes.experimental.masked_sql_gen_with_local_prompt_explain import \
    MASKED_GEN_SQL_WITH_LOCAL_EXPLAIN_PROMPT
from src.pipeline.pipes.llm.prompt_stage import PromptStage
from src.pipeline.stage import requires, provides

from src.store.dp_repo import Datapoint


@requires({'symbolic_sql_instructions', 'symbolic_schema'})
@provides({'repaired_symbolic_sql_instructions'})
class RepairSymbolicInstructions(PromptStage):
    def __init__(self, conf: ExperimentConfig):
        super().__init__(conf, conf.models.sql_gen)

    def _process_output(self, dp: Datapoint, output: str):
        return output

    def _get_prompt(self, dp: Datapoint) -> str:
        row = dp.state
        symbolic_instructions = row.symbolic_sql_instructions
        symbolic_schema = row.symbolic_schema
        symbolic_question = row.symbolic_question
        # symbolic_local_sql = row.symbolic_local_sql
        return FIX_SYMBOLIC_INSTRUCTIONS_PROMPT.format(question=symbolic_question,instructions=symbolic_instructions, schema=symbolic_schema)
