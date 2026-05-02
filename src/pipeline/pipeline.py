from loguru import logger

from src.pipeline.stage import PipelineStage
from src.store.dp_repo import DatapointRepository, Datapoint


class Pipeline:
    stages: list[PipelineStage]

    def __init__(self, stages: list[PipelineStage]):
        self.stages = []
        self.crud = DatapointRepository()
        for stage in stages:
            self.register_stage(stage)

    def register_stage(self, stage: PipelineStage):
        self.stages.append(stage)
        stage.set_stage_num(len(self.stages))

    async def run(self, dp: Datapoint) -> Datapoint:
        cached_dp = self.crud.read(dp.idx)
        if cached_dp is None:
            logger.info(f"Cache MISS: {dp.idx}")
            cached_dp = dp
        else:
            logger.info(f"Cache HIT: {dp.idx}")
        updated = cached_dp
        for stage in self.stages:
            updated = await stage.process(updated)
            self.crud.upsert(updated)
        return updated
