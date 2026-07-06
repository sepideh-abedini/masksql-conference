import os
import sys

from loguru import logger

from src.conf.expr_conf_tpl import ExperimentConfig
from src.pipeline.invalid_pipeline_exception import InvalidPipelineException
from src.pipeline.stage import PipelineStage
from src.store.dp_idx import DatapointIdx
from src.store.dp_repo_new import DatapointRepositoryNew, Datapoint
from src.store.state import State
from src.utils.async_utils import run_async, run_async_single_arg

OVERRIDE_STAGE = int(os.environ.get('OVERRIDE_STAGE', sys.maxsize))

pipe_logger = logger.bind(type="pipe")


class Pipeline:
    conf: ExperimentConfig
    stages: list[PipelineStage]

    def __init__(self, conf: ExperimentConfig, stages: list[PipelineStage]):
        self.stages = stages
        self.conf = conf
        self.crud = DatapointRepositoryNew()

    def validate(self):
        provided = set()
        for stage in self.stages:
            if not stage.requires.issubset(provided):
                raise InvalidPipelineException(f"Stage {stage} requires {stage.requires} but provided {provided}")
            # TODO: disable for now
            # if len(stage.provides.intersection(provided)) > 0:
            #     raise InvalidPipelineException(f"Stage {stage} rewrites keys: {provided.intersection(stage.provides)}")

            if not stage.requires.union(stage.provides).issubset(set(State.model_fields)):
                raise InvalidPipelineException(
                    f"Stage {stage} uses invalid fields: {stage.requires.union(stage.provides) - set(State.model_fields)}")

            provided.update(stage.provides)

        pipe_logger.info(f"[{self.conf.idx}] Pipeline is valid [{len(self.stages)}]!")
        for i, stage in enumerate(self.stages):
            stage_num = i + 1
            pipe_logger.info(f"\tStage {stage_num}: {stage}")

    async def run(self, idx: DatapointIdx) -> Datapoint:
        cached_dp = self.crud.read_latest(idx.serialize_to_string())
        updated = cached_dp
        for i, stage in enumerate(self.stages):
            stage_num = i + 1
            try:
                if updated.stage >= stage_num:
                    continue
                updated = await stage.process_single(updated)
                updated.stage = stage_num
                self.crud.upsert(updated)
            except Exception as e:
                raise Exception(f"Stage {i}:{stage.name} failed for {dp.idx}!") from e

        return updated

    async def run_all(self, ids: list[DatapointIdx]) -> list[Datapoint]:
        dps = await run_async_single_arg(self.run, ids, desc="Pipeline")
        return dps
