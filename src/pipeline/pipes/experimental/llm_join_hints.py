from src.conf.expr_conf_tpl import ExperimentConfig
from src.pipeline.pipes.experimental.llm_join_hint_prompt import LLM_JOIN_HINT_PROMPT
from src.pipeline.pipes.experimental.masked_sql_gen_prompt_explain import MASKED_GEN_SQL_EXPLAIN_PROMPT
from src.pipeline.pipes.experimental.masked_sql_gen_with_local_prompt_explain import \
    MASKED_GEN_SQL_WITH_LOCAL_EXPLAIN_PROMPT
from src.pipeline.pipes.experimental.tmp_llm_gen_prompt import TMP_LLM_GEN_PROMPT
from src.pipeline.pipes.llm.prompt_stage import PromptStage
from src.pipeline.stage import requires, provides

from src.store.dp_repo import Datapoint

import re


def extract_code_block(text: str) -> str | None:
    m = re.search(r".*```(?:\w+)?(.*)```.*", text, re.DOTALL)
    return m.group(1) if m else None


from loguru import logger


@provides({'symbolic_join_hint'})
class LlmJoinHint(PromptStage):
    def __init__(self, conf: ExperimentConfig):
        super().__init__(conf, conf.models.sql_gen)

    def _process_output(self, dp: Datapoint, output: str):
        # print(f"Join hint output:\n{output}")
        join_hints = extract_code_block(output)
        # logger.info(f"Join hints raw output: {output}")
        # logger.info(f"Extracted hints: {join_hints}")
        if join_hints is None:
            raise RuntimeError(f"Failed to extract join hints from: {output}")
        return join_hints

    def _get_prompt(self, dp: Datapoint) -> str:
        row = dp.state
        symbolic_question = row.symbolic_question
        symbolic_schema = row.symbolic_schema
        return LLM_JOIN_HINT_PROMPT.format(question=symbolic_question, schema=symbolic_schema)
