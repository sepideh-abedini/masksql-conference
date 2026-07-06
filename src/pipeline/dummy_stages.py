import asyncio
import random
import time

from src.pipeline.stage import PipelineStage
from src.store.dp_repo import Datapoint


class Stage1(PipelineStage):

    async def _process_internal_single(self, d: Datapoint) -> Datapoint:
        await asyncio.sleep(random.randint(1, 5))
        d.output["field1"] = "value1"
        return d


class Stage2(PipelineStage):

    async def _process_internal_single(self, d: Datapoint) -> Datapoint:
        await asyncio.sleep(random.randint(1, 5))
        d.output["field2"] = "value2"
        return d


class Stage3(PipelineStage):

    async def _process_internal_single(self, d: Datapoint) -> Datapoint:
        await asyncio.sleep(random.randint(1, 5))
        d.output["field3"] = "value3"
        return d
