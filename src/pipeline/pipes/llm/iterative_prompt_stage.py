from abc import abstractmethod, ABC
from json import JSONDecodeError
from typing import Any

from loguru import logger

from src.conf.expr_conf_tpl import ExperimentConfig
from src.pipeline.pipeline import InvalidPipelineException
from src.pipeline.pipes.llm.prompt_stage import PromptStage
from src.pipeline.stage import PipelineStage, StateUpdate
from src.store.dp_repo import Datapoint, State
from src.utils.llm_util import send_prompt


class IterativePromptStage(PromptStage, ABC):
    prop_name: str
    model: str
    num_itrs: int

    def __init__(self, conf: ExperimentConfig, model: str, num_itrs: int = 1):
        super().__init__(conf, model)
        self.num_itrs = num_itrs

    def _get_prompt(self, dp: Datapoint) -> str:
        raise NotImplementedError("Get prompt should not be called")

    @abstractmethod
    def _get_prompt_next_itr(self, dp: Datapoint, res_list: list, i: int) -> str:
        pass

    @abstractmethod
    def _process_res_list(self, dp: Datapoint, res_list: list) -> Any:
        pass

    async def _process_internal_single(self, d: Datapoint) -> StateUpdate:
        res_list = []
        for i in range(self.num_itrs):
            logger.info(f"Iteration {i + 1} of {self.num_itrs}")
            prompt = self._get_prompt_next_itr(d, res_list, i)
            # logger.info(f"Iteration {i + 1} prompt:\n {prompt}")
            res = await self._prompt_llm(d, prompt)
            if res is not None:
                res_list.append(res)
            logger.info(f"Iteration {i + 1} result: {res}")
        final_output = self._process_res_list(d, res_list)
        return {self.prop_name: final_output}
