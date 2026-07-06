from collections.abc import Callable

from src.conf.expr_conf_tpl import ExperimentConfig
from src.pipeline.pipes.experimental.llm_join_hints import extract_code_block
from src.pipeline.pipes.llm.batch_prompt_stage import BatchPromptStage, T
from src.pipeline.pipes.llm.prompt_stage import PromptStage
from src.pipeline.stage import provides, PipelineStage
from src.store.dp_repo import Datapoint


@provides({'free_text'})
class SimplePromptSingle(PromptStage):

    def __init__(self, conf: ExperimentConfig):
        super().__init__(conf, conf.models.sql_gen)

    def _process_output(self, dp: Datapoint, output: str):
        idx = extract_code_block(output)
        return idx

    def _get_prompt(self, dp: Datapoint) -> str:
        return f"Return the string in a code block '{dp.input.idx}'."


@provides({'free_text'})
class SimplePromptBatch(BatchPromptStage):
    def __init__(self, conf: ExperimentConfig):
        super().__init__(conf, conf.models.sql_gen)

    def _process_output(self, dps: list[Datapoint], output: str) -> list[T]:
        ids = extract_code_block(output)
        ids = ids.split(",")
        assert len(ids) == len(dps)
        return ids

    def _get_prompt(self, dps: list[Datapoint]) -> str:
        ids = ",".join(list(map(lambda dp: dp.input.idx, dps)))
        return f"Return the string in a code block '{ids}'."
