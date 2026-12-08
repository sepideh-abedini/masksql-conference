from abc import abstractmethod, ABC
from json import JSONDecodeError
from typing import Any

from loguru import logger

from src.conf.expr_conf_tpl import ExperimentConfig
from src.pipeline.invalid_pipeline_exception import InvalidPipelineException
from src.pipeline.stage import PipelineStage, StateUpdate
from src.store.dp_repo_new import Datapoint
from src.store.state import State
from src.pipeline.pipes.llm.token_trace import record_usage
from src.utils.llm_util import send_prompt


class PromptStage(PipelineStage, ABC):
    prop_name: str
    model: str

    def __init__(self, conf: ExperimentConfig, model: str):
        super().__init__(conf)
        self.model = model
        logger.info(f"[Stage]: {self.name} initialized with model {self.model}")
        if len(self.provides) != 1:
            raise InvalidPipelineException(
                f"PromptStage {self.name} must provide exactly one property, but provided {self.provides}")

    @property
    def prop_name(self):
        return next(iter(self.provides))

    async def _prompt_llm(self, dp: Datapoint, prompt: str) -> str:
        try:
            res, usage = await send_prompt(prompt, model=self.model)
            record_usage(self, [dp], usage)
            if res is None:
                logger.error(f"LLM Prompting failed! res is None!!!!!")
                raise RuntimeError
        except JSONDecodeError as e:
            logger.error(f"Sending prompt failed: {e}")
            raise RuntimeError
        except TimeoutError as e:
            logger.error(f"Sending prompt timed out: {e}")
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

    async def _process_internal_single(self, d: Datapoint) -> StateUpdate:
        prompt = self._get_prompt(d)
        res = await self._prompt_llm(d, prompt)
        return {self.prop_name: res}
