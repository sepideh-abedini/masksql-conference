from src.pipeline.pipes.utils.readonly_stage import ReadonlyStage
from src.store.dp_repo import Datapoint


class PrintDatapoint(ReadonlyStage):

    async def read(self, d: Datapoint):
        print(d.order, d.idx)
