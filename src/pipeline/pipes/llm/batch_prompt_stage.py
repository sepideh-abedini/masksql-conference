from abc import abstractmethod, ABC
from json import JSONDecodeError
from typing import Any, TypeVar, Generic

from loguru import logger

from src.conf.expr_conf_tpl import ExperimentConfig
from src.pipeline.invalid_pipeline_exception import InvalidPipelineException
from src.pipeline.stage import PipelineStage, StateUpdate
from src.store.dp_repo_new import Datapoint
from src.store.state import State
from src.pipeline.pipes.llm.token_trace import record_usage
from src.utils.llm_util import send_prompt

T = TypeVar("T")


class BatchPromptStage(PipelineStage, ABC, Generic[T]):
    prop_name: str
    model: str

    def __init__(self, conf: ExperimentConfig, model: str):
        super().__init__(conf)
        self.model = model
        self.batch_size = conf.batch_size
        logger.info(f"[Stage]: {self.name} initialized with model {self.model}")
        if len(self.provides) != 1:
            raise InvalidPipelineException(
                f"PromptStage {self.name} must provide exactly one property, but provided {self.provides}")

    @property
    def prop_name(self):
        return next(iter(self.provides))

    async def _prompt_llm(self, dps: list[Datapoint], prompt: str) -> list[T]:
        try:
            res, usage = await send_prompt(prompt, model=self.model)
            record_usage(self, dps, usage)
            if res is None:
                logger.error(f"LLM Prompting failed! res is None!!!!!")
                raise RuntimeError
        except JSONDecodeError as e:
            logger.error(f"Sending prompt failed: {e}")
            raise RuntimeError
        except Exception as e:
            logger.error(f"Sending prompt failed: {e}")
            raise e
        processed_res = self._process_output(dps, res)
        return processed_res

    @abstractmethod
    def _process_output(self, dps: list[Datapoint], output: str) -> list[T]:
        pass

    @abstractmethod
    def _get_prompt(self, dps: list[Datapoint]) -> str:
        pass

    async def _process_internal_single(self, d: Datapoint) -> StateUpdate:
        raise NotImplementedError("BatchPromptStage should not be called with single datapoint")

    async def _process_internal_batch(self, dps: list[Datapoint], batch_index: int) -> list[StateUpdate]:
        prompt = self._get_prompt(dps)
        results = await self._prompt_llm(dps, prompt)
        return [{self.prop_name: res} for res in results]
