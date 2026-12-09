from itertools import repeat
from queue import PriorityQueue

from loguru import logger

from src.conf.expr_conf_tpl import ExperimentConfig
from src.env import env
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


class BatchPipeline:
    conf: ExperimentConfig
    stages: list[PipelineStage]

    def __init__(self, conf: ExperimentConfig, stages: list[PipelineStage]):
        self.stages = stages
        self.conf = conf
        self.crud = DatapointRepositoryNew()
        self.task_queue = PriorityQueue()

    async def run_all(self, ids: list[DatapointIdx]):
        dps = self.crud.read_ids_override(ids)
        for i, stage in enumerate(self.stages):
            dps = await self.run_stage(i, stage, dps)

    async def run_stage(self, stage_index, stage: PipelineStage, dps: list[Datapoint]):
        batches = to_batches(dps, stage.batch_size)
        args = list(zip(repeat(stage_index), repeat(stage), batches, range(len(batches))))
        batch_results = await run_async(self.run_batch, args, desc=f"Running stage {stage_index}: {stage.name}")
        return sum(batch_results, [])

    async def run_batch(self, stage_index, stage: PipelineStage, batch: list[Datapoint], batch_index: int) -> list[
        Datapoint]:
        min_batch_stage = min(list(map(lambda dp: dp.stage, batch)))
        ids = [str(dp.idx) for dp in batch]
        if stage_index < env.override_stage and stage_index <= min_batch_stage and stage.cached:
            pipe_logger.debug(f"Stage {stage_index} {stage.name} cached, skipping batch {batch_index}: {ids}")
            return batch
        pipe_logger.debug(f"Stage {stage_index} {stage.name} running batch {batch_index}: {ids}")
        updated_batch = await stage.process_batch(batch, batch_index)
        for updated_dp in updated_batch:
            updated_dp.stage = stage_index
            self.crud.upsert(updated_dp)
        return updated_batch

    def validate(self):
        pass
