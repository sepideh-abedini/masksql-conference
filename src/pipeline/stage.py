from abc import abstractmethod, ABC
from typing import Dict, Any, ClassVar

from src.conf.expr_conf_tpl import ExperimentConfig
from src.store.state import Latency, State
from loguru import logger

from src.store.dp_repo_new import Datapoint
from src.utils.async_utils import run_async, run_async_single_arg
from src.utils.time_utils import Timer


class PipelineExecException(Exception):
    pass


def update_and_validate(state: State, update: dict):
    current = state.model_dump(mode="python")
    current.update(update)
    return State.model_validate(current)


def requires(fields: set[str]):
    def decorator(cls):
        cls.requires = set(fields)
        return cls

    return decorator


def provides(fields: set[str]):
    def decorator(cls):
        cls.provides = set(fields)
        return cls

    return decorator


type StateUpdate = Dict[str, Any]


class PipelineStage(ABC):
    __stage_num: int
    conf: ExperimentConfig
    batch_size: int = 1
    track: bool = True
    cached: bool = True

    requires: ClassVar[frozenset[str]] = frozenset()
    provides: ClassVar[frozenset[str]] = frozenset()

    def __init__(self, conf: ExperimentConfig):
        self.conf = conf
        logger.info(f"Created stage {self.name}")

    @property
    def name(self) -> str:
        return f"{self.__class__.__name__}"

    def __str__(self):
        return f"{self.name}"

    async def process_batch(self, dps: list[Datapoint], batch_index: int) -> list[Datapoint]:
        for d in dps:
            self.validate_state_requirements(d)
        updates_list = await self._process_internal_batch(dps, batch_index)
        for d, updates in zip(dps, updates_list):
            self.validate_state_updates(d, updates)
            d.state = update_and_validate(d.state, updates)
        return dps

    async def process_single(self, d: Datapoint) -> Datapoint:
        self.validate_state_requirements(d)
        state_updates = await self._process_tracked(d)
        self.validate_state_updates(d, state_updates)
        d.state = update_and_validate(d.state, state_updates)
        return d

    def validate_state_requirements(self, d: Datapoint):
        for prop in self.requires:
            if getattr(d.state, prop) is None:
                self.log_state(d)
                raise PipelineExecException(f"Missing required state property: {prop} in Stage {self.name}")

    def validate_state_updates(self, d: Datapoint, updates: Dict[str, Any]):
        if set(updates.keys()) != self.provides:
            self.log_state(d)
            raise PipelineExecException(
                f"Invalid state updates in stage {self.name}: {set(updates.keys())}, expected: {self.provides}")

    def log_state(self, d: Datapoint):
        fields = d.state.model_dump(exclude_none=True).keys()
        logger.debug(f"Stage {self.name} failed on {d.idx}, state fields: {list(fields)}")

    async def _process_tracked(self, d: Datapoint) -> Dict[str, Any]:
        timer = Timer.start()
        updates = await self._process_internal_single(d)
        if self.track:
            latency = Latency(stage=self.name, seconds=timer.lap())
            d.state.latency_trace.append(latency)
        return updates

    @abstractmethod
    async def _process_internal_single(self, d: Datapoint) -> Dict[str, Any]:
        return dict()

    async def _process_internal_batch(self, dps: list[Datapoint], batch_index: int) -> list[Dict[str, Any]]:
        updates = await run_async_single_arg(self._process_tracked, dps)
        return updates
