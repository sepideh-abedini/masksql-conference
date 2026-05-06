from abc import abstractmethod, ABC

from loguru import logger

from src.conf.expr_conf_tpl import ExperimentConfig
from src.store.dp_repo import Datapoint


class PipelineStage(ABC):
    __stage_num: int

    def configure(self, conf: ExperimentConfig):
        logger.info(f"Stage {self.__class__.__name__} [{self.__stage_num}] configured")
        pass

    async def process(self, d: Datapoint) -> Datapoint:
        if d.stage >= self.__stage_num:
            logger.info(f"Skipping stage {self.__stage_num} for {d.idx}")
            return d
        res = await self._process_internal(d)
        res.stage = self.__stage_num
        logger.info(f"Stage [{self.__stage_num}] done for {d.idx}")
        return res

    @abstractmethod
    async def _process_internal(self, d: Datapoint) -> Datapoint:
        pass

    def set_stage_num(self, stage_num: int):
        self.__stage_num = stage_num
