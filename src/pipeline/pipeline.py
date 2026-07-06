from collections import deque
from itertools import repeat
from queue import PriorityQueue

from loguru import logger

from src.conf.expr_conf_tpl import ExperimentConfig
from src.pipeline.stage import PipelineStage
from src.store.dp_idx import DatapointIdx
from src.store.dp_repo_new import DatapointRepositoryNew, Datapoint
from src.utils.async_utils import run_async

pipe_logger = logger.bind(type="pipe")


def to_batches(dps: list[Datapoint], batch_size: int) -> list[list[Datapoint]]:
    batch_dict = dict()
    for dp in dps:
        batch_idx = dp.order // batch_size
        batch_dict.setdefault(batch_idx, []).append(dp)
    return list(batch_dict.values())


class Pipeline:
    conf: ExperimentConfig
    stages: list[PipelineStage]

    def __init__(self, conf: ExperimentConfig, stages: list[PipelineStage]):
        self.stages = stages
        self.conf = conf
        self.crud = DatapointRepositoryNew()
        self.task_queue = PriorityQueue()

    async def run_all(self, ids: list[DatapointIdx]):
        dps = self.crud.read_ids(ids)
        for stage in self.stages:
            await self.run_stage(stage, dps)

    async def run_stage(self, stage: PipelineStage, dps: list[Datapoint]):
        batches = to_batches(dps, stage.batch_size)
        args = list(zip(repeat(stage), batches))
        await run_async(self.run_batch, args, desc=f"Running stage {stage.name}")
        # for batch in batches:
        #     await self.run_batch(stage, batch)

    async def run_batch(self, stage: PipelineStage, batch: list[Datapoint]):
        updated_batch = await stage.process_batch(batch)
        for updated_dp in updated_batch:
            self.crud.upsert(updated_dp)
        return updated_batch

    def validate(self):
        pass
