from abc import abstractmethod, ABC

from src.store.repository import Datapoint
from loguru import logger


class PipelineStage(ABC):
    __stage_num: int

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
