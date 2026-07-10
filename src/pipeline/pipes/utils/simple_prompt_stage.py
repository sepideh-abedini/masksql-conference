from collections.abc import Callable

from src.conf.expr_conf_tpl import ExperimentConfig
from src.pipeline.pipes.llm.prompt_stage import PromptStage
from src.pipeline.stage import provides
from src.store.dp_repo import Datapoint


def prompt_step(dst: str, prompt_conc: Callable[[Datapoint], str]) -> type[PromptStage]:
    @provides({dst})
    class SimplePrompt(PromptStage):

        def __init__(self, conf: ExperimentConfig):
            super().__init__(conf, conf.models.linking)
            self.prompt_conc = prompt_conc

        def _process_output(self, dp: Datapoint, output: str):
            return output

        def _get_prompt(self, dp: Datapoint) -> str:
            prompt = prompt_conc(dp)
            return prompt

    SimplePrompt.__name__ = f"SimplePrompt_{dst}"
    SimplePrompt.__qualname__ = SimplePrompt.__name__

    return SimplePrompt
