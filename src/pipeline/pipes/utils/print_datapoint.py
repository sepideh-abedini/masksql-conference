import asyncio
import random

from src.pipeline.pipes.utils.readonly_stage import ReadonlyStage
from src.store.dp_repo import Datapoint


class PrintDatapoint(ReadonlyStage):

    async def read(self, d: Datapoint):
        sleep_duration = random.uniform(2, 8)
        await asyncio.sleep(sleep_duration)
