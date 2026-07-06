import os
from typing import Dict, List

RANDOM_SEED = int(os.getenv("RANDOM_SEED", 458))

from src.conf.expr_conf_tpl import ExperimentConfig
from src.pipeline.stage import PipelineStage
from src.store.dp_repo import Datapoint


class AddConstantProp(PipelineStage):
    def __init__(self, conf: ExperimentConfig, prop, const_value):
        super().__init__(conf)
        self.prop = prop
        self.const_value = const_value

    async def _process_internal_single(self, d: Datapoint) -> Datapoint:
        d.state[self.prop] = self.const_value
        return d


class Counter(PipelineStage):
    def __init__(self, conf: ExperimentConfig, label="Count"):
        super().__init__(conf)
        self.label = label
        self.count = 0

    async def _process_internal_single(self, d: Datapoint) -> Datapoint:
        self.count += 1
        return d


class FilterProps(PipelineStage):
    def __init__(self, conf: ExperimentConfig, props: List[str]):
        super().__init__(conf)
        self.props = props

    async def _process_internal_single(self, d: Datapoint) -> Datapoint:
        new_state = {}
        for prop in self.props:
            if prop in d.state:
                new_state[prop] = d.state[prop]
        d.state = new_state
        return d


class RenameProps(PipelineStage):
    def __init__(self, conf: ExperimentConfig, rename_map: Dict[str, str]):
        super().__init__(conf)
        self.rename_map = rename_map

    async def _process_internal_single(self, d: Datapoint) -> Datapoint:
        for old_prop, new_prop in self.rename_map.items():
            if old_prop in d.state:
                d.state[new_prop] = d.state.pop(old_prop)
        return d
