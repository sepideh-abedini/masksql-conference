from abc import abstractmethod, ABC
from json import JSONDecodeError
from typing import Any

from loguru import logger

from src.conf.expr_conf_tpl import ExperimentConfig
from src.pipeline.stage import PipelineStage
from src.store.dp_repo import Datapoint, State
from src.utils.llm_util import send_prompt


class PromptStage(PipelineStage, ABC):
    prop_name: str
    model: str

    def __init__(self, conf: ExperimentConfig, prop_name: str, model: str):
        super().__init__(conf)
        self.prop_name = prop_name
        self.model = model

    async def _prompt_llm(self, dp: Datapoint, prompt: str) -> str:
        try:
            res = await send_prompt(prompt, model=self.model)
            if res is None:
                logger.error(f"LLM Prompting failed! res is None!!!!!")
                raise RuntimeError
        except JSONDecodeError as e:
            logger.error(f"Sending prompt failed: {e}")
            raise RuntimeError
        except Exception as e:
            logger.error(f"Sending prompt failed: {e}")
            raise e
        processed_res = self._process_output(dp, res)
        return processed_res

    @abstractmethod
    def _process_output(self, dp: Datapoint, output: str):
        pass

    @abstractmethod
    def _get_prompt(self, dp: Datapoint) -> str:
        pass

    async def _process_internal(self, d: Datapoint) -> State:
        prompt = self._get_prompt(d)
        res = await self._prompt_llm(d, prompt)
        state = d.state
        if self.prop_name in state and isinstance(state[self.prop_name], dict) and isinstance(res, dict):
            state[self.prop_name] = state[self.prop_name] | res
        else:
            state[self.prop_name] = res
        return state
