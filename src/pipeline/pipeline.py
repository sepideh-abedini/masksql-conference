import os
import sys

from loguru import logger

from src.conf.expr_conf_tpl import ExperimentConfig
from src.pipeline.invalid_pipeline_exception import InvalidPipelineException
from src.pipeline.stage import PipelineStage
from src.store.dp_repo import DatapointRepository, Datapoint, State

OVERRIDE_STAGE = int(os.environ.get('OVERRIDE_STAGE', sys.maxsize))

pipe_logger = logger.bind(type="pipe")


class Pipeline:
    conf: ExperimentConfig
    stages: list[PipelineStage]

    def __init__(self, conf: ExperimentConfig, stages: list[PipelineStage]):
        self.stages = stages
        self.conf = conf
        self.crud = DatapointRepository()

    def validate(self):
        provided = set()
        for stage in self.stages:
            if not stage.requires.issubset(provided):
                raise InvalidPipelineException(
                    f"Stage {stage} requires {stage.requires} but provided {provided}"
                )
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

    async def run(self, dp: Datapoint) -> Datapoint:
        cached_dp = self.crud.read(dp.idx)
        if cached_dp is None:
            pipe_logger.info(f"Cache MISS: {dp.idx}")
            cached_dp = dp
        else:
            pipe_logger.info(f"Cache HIT: {cached_dp.idx} [stage={cached_dp.stage}]")
        updated = cached_dp
        for i, stage in enumerate(self.stages):
            stage_num = i + 1
            logger.trace(f"START {dp.idx} -> {stage_num}-{stage.name}")
            override = stage_num >= OVERRIDE_STAGE
            if updated.stage >= stage_num and not override:
                pipe_logger.info(f"Skipping stage {stage} for {updated.idx}")
            else:
                updated = await stage.process(updated)
                updated.stage = stage_num
                pipe_logger.info(f"Stage {stage} done for {updated.idx}")
                self.crud.upsert(updated)
                pipe_logger.info(f"Performed {dp.idx} -> {stage_num}-{stage.name}")
            pipe_logger.info(f"FINISH {dp.idx} -> {stage_num}-{stage.name}")
        return updated
