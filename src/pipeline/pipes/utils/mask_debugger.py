from src.pipeline.pipes.utils.readonly_stage import ReadonlyStage
from src.store.dp_repo import Datapoint


class MaskDebugger(ReadonlyStage):

    async def read(self, d: Datapoint):
        print("*" * 100)
        print(d.idx)
        print(d.input.keys())
        print(d.state.keys())
