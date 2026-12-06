import random
import sys

from loguru import logger

from src.pipeline.stage import PipelineStage, StateUpdate
from src.store.dp_repo_new import Datapoint


class FixBatchOrder(PipelineStage):
    batch_size = sys.maxsize

    async def _process_internal_single(self, d: Datapoint) -> StateUpdate:
        return dict()

    async def _process_internal_batch(self, dps: list[Datapoint], batch_index: int) -> list[StateUpdate]:
        ordered = sorted(dps, key=lambda d: d.input.idx)
        random.Random(self.conf.seed).shuffle(ordered)
        for i, d in enumerate(ordered):
            d.order = i
        logger.info(f"Batch order fixed for {len(dps)} datapoints")
        return [dict() for _ in dps]
