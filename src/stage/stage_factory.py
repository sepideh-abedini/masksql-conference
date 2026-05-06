from abc import ABC, abstractmethod

from src.conf.expr_conf_tpl import ExperimentConfig
from src.pipeline.stage import PipelineStage


class StageFactory(ABC):
    conf: ExperimentConfig

    def __init__(self, conf: ExperimentConfig):
        self.conf = conf

    @abstractmethod
    def create(self) -> list[PipelineStage]:
        pass
