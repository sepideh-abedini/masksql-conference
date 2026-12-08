from abc import abstractmethod

from src.conf.expr_conf_tpl import ExperimentConfig
from src.pipeline.stage import PipelineStage, StateUpdate
from src.store.dp_repo_new import Datapoint
from src.store.state import State


class ReadonlyStage(PipelineStage):
    cached = False

    def __init__(self, conf: ExperimentConfig):
        super().__init__(conf)

    @abstractmethod
    async def read(self, d: Datapoint):
        pass

    async def _process_internal_single(self, d: Datapoint) -> StateUpdate:
        await self.read(d)
        return dict()
