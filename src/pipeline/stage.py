from abc import abstractmethod, ABC

from src.conf.expr_conf_tpl import ExperimentConfig
from src.store.dp_repo import Datapoint, State


class PipelineStage(ABC):
    __stage_num: int
    conf: ExperimentConfig
    force: bool

    def __init__(self, conf: ExperimentConfig, force: bool = False):
        self.conf = conf
        self.force = force

    @property
    def name(self) -> str:
        return f"{self.__class__.__name__}"

    def __str__(self):
        return f"{self.name}"

    async def process(self, d: Datapoint) -> Datapoint:
        updated_state = await self._process_internal(d)
        d.state = d.state | updated_state
        return d

    @abstractmethod
    async def _process_internal(self, d: Datapoint) -> State:
        pass
