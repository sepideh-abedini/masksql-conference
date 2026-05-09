import os
import sys

from loguru import logger

from src.conf.expr_conf_tpl import ExperimentConfig
from src.pipeline.stage import PipelineStage
from src.store.dp_repo import DatapointRepository, Datapoint

OVERRIDE_STAGE = int(os.environ.get('OVERRIDE_STAGE', sys.maxsize))


class InvalidPipelineException(Exception):
    pass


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
            if len(stage.provides.intersection(provided)) > 0:
                raise InvalidPipelineException(f"Stage {stage} rewrites keys: {provided.intersection(stage.provides)}")
            provided.update(stage.provides)
        logger.info("Pipeline is valid!")
        for i, stage in enumerate(self.stages):
            logger.info(f"\tStage {i}: {stage}")

    async def run(self, dp: Datapoint) -> Datapoint:
        cached_dp = self.crud.read(dp.idx)
        if cached_dp is None:
            logger.info(f"Cache MISS: {dp.idx}")
            cached_dp = dp
        else:
            logger.info(f"Cache HIT: {cached_dp.idx} [stage={cached_dp.stage}]")
        updated = cached_dp
        for i, stage in enumerate(self.stages):
            stage_num = i + 1
            if stage_num <= updated.stage and stage_num < OVERRIDE_STAGE:
                logger.info(f"Skipping stage {stage} for {updated.idx}")
            else:
                updated = await stage.process(updated)
                updated.stage = stage_num
                logger.info(f"Stage {stage} done for {updated.idx}")
                self.crud.upsert(updated)
        return updated
