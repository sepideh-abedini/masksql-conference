from src.conf.expr_conf_tpl import ExperimentConfig
from src.pipeline.stage import PipelineStage, StateUpdate, requires, provides
from src.store.dp_repo import Datapoint


def copy_from_input(src: str, dst: str) -> type[PipelineStage]:
    @provides({dst})
    class CopyStep(PipelineStage):
        src: str
        dst: str

        def __init__(self, conf: ExperimentConfig):
            super().__init__(conf)
            self.src = src
            self.dst = dst

        async def _process_internal(self, d: Datapoint) -> StateUpdate:
            value = getattr(d.input, self.src)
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

        async def _process_internal(self, d: Datapoint) -> StateUpdate:
            value = getattr(d.state, self.src)
            return {self.dst: value}

    CopyStep.__name__ = f"CopyStep_{src}_to_{dst}"
    CopyStep.__qualname__ = CopyStep.__name__

    return CopyStep
