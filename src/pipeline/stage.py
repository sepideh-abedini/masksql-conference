from abc import abstractmethod, ABC

from src.conf.expr_conf_tpl import ExperimentConfig
from src.store.dp_repo import Datapoint


class PipelineStage(ABC):
    __stage_num: int
    conf: ExperimentConfig

    def __init__(self, conf: ExperimentConfig):
        self.conf = conf

    @property
    def name(self) -> str:
        return f"{self.__class__.__name__}"

    def __str__(self):
        return f"{self.name}"

    @abstractmethod
    async def process(self, d: Datapoint) -> Datapoint:
        pass
