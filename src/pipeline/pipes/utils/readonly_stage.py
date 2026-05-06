from abc import abstractmethod

from src.conf.expr_conf_tpl import ExperimentConfig
from src.pipeline.stage import PipelineStage
from src.store.dp_repo import Datapoint


class ReadonlyStage(PipelineStage):
    def __init__(self, conf: ExperimentConfig):
        super().__init__(conf, force=True)

    @abstractmethod
    async def read(self, d: Datapoint):
        pass

    async def process(self, d: Datapoint):
        await self.read(d)
        return d
