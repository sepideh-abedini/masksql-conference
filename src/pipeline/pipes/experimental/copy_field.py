from collections.abc import Callable
from typing import Any

from src.conf.expr_conf_tpl import ExperimentConfig
from src.pipeline.stage import PipelineStage, StateUpdate, requires, provides
from src.store.dp_repo_new import Datapoint


def copy_from_input(src: str, dst: str, mapper: Callable[[Any], Any] = lambda x: x) -> type[PipelineStage]:
    @provides({dst})
    class CopyStep(PipelineStage):
        src: str
        dst: str
        mapper: Callable[[Any], Any]

        def __init__(self, conf: ExperimentConfig):
            super().__init__(conf)
            self.src = src
            self.dst = dst
            self.mapper = mapper

        async def _process_internal_single(self, d: Datapoint) -> StateUpdate:
            value = getattr(d.input, self.src)
            value = self.mapper(value)
            return {self.dst: value}

    CopyStep.__name__ = f"CopyStep_{src}_to_{dst}"
    CopyStep.__qualname__ = CopyStep.__name__

    return CopyStep


def copy_from_state(src: str, dst: str) -> type[PipelineStage]:
    @requires({src})
    @provides({dst})
    class CopyStep(PipelineStage):
        src: str
        dst: str

        def __init__(self, conf: ExperimentConfig):
            super().__init__(conf)
            self.src = src
            self.dst = dst

        async def _process_internal_single(self, d: Datapoint) -> StateUpdate:
            value = getattr(d.state, self.src)
            return {self.dst: value}

    CopyStep.__name__ = f"CopyStep_{src}_to_{dst}"
    CopyStep.__qualname__ = CopyStep.__name__

    return CopyStep


def constant_fill(dst: str, const_value: Any) -> type[PipelineStage]:
    @provides({dst})
    class SetPropConstant(PipelineStage):
        const_value: str
        dst: str

        def __init__(self, conf: ExperimentConfig):
            super().__init__(conf)
            self.const_value = const_value
            self.dst = dst

        async def _process_internal_single(self, d: Datapoint) -> StateUpdate:
            return {self.dst: self.const_value}

    SetPropConstant.__name__ = f"SetPropConstant_{dst}_to_{const_value}"
    SetPropConstant.__qualname__ = SetPropConstant.__name__

    return SetPropConstant
