from src.pipeline.stage import PipelineStage
from src.store.repository import Datapoint


class Pipeline:
    stages: list[PipelineStage]

    def __init__(self, stages: list[PipelineStage]):
        self.stages = []
        for stage in stages:
            self.register_stage(stage)

    def register_stage(self, stage: PipelineStage):
        self.stages.append(stage)
        stage.set_stage_num(len(self.stages))

    async def run(self, dp: Datapoint) -> Datapoint:
        updated = dp
        for stage in self.stages:
            updated = await stage.process(updated)
        return updated
