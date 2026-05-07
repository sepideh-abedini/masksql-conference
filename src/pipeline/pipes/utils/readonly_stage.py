from abc import abstractmethod

from src.conf.expr_conf_tpl import ExperimentConfig
from src.pipeline.stage import PipelineStage
from src.store.dp_repo import Datapoint, State


class ReadonlyStage(PipelineStage):
    def __init__(self, conf: ExperimentConfig):
        super().__init__(conf, force=True)

    @abstractmethod
    async def read(self, d: Datapoint):
        pass

    async def _process_internal(self, d: Datapoint) -> State:
        await self.read(d)
        return d.state
