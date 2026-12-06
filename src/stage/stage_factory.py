from abc import ABC, abstractmethod
from collections.abc import Mapping, Sequence
from operator import attrgetter
from typing import Any

from src.conf.expr_conf_tpl import ExperimentConfig
from src.pipeline.stage import PipelineStage


class StageFactory(ABC):
    conf: ExperimentConfig

    def __init__(self, conf: ExperimentConfig):
        self.conf = conf

    @abstractmethod
    def create(self) -> list[PipelineStage]:
        pass


def match(flag: str, cases: Mapping[Any, Sequence[type[PipelineStage]]]) -> type[StageFactory]:
    class Match(StageFactory):
        def create(self) -> list[PipelineStage]:
            value = attrgetter(flag)(self.conf)
            stages = cases.get(value, [])
            return [stage_class(self.conf) for stage_class in stages]

    keys = ", ".join(map(str, cases))
    Match.__name__ = f"Match_{flag}[{keys}]"
    Match.__qualname__ = Match.__name__
    return Match


def ite(
    flag: str,
    then: Sequence[type[PipelineStage]],
    otherwise: Sequence[type[PipelineStage]] = (),
) -> type[StageFactory]:
    cases = {True: then, False: otherwise}
    return match(flag, cases)
