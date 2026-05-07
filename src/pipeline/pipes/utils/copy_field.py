from src.pipeline.stage import PipelineStage
from src.store.dp_repo import Datapoint


class CopyTransformer(PipelineStage):

    def __init__(self, src, dst):
        super().__init__(force=True)
        self.src = src
        self.dst = dst

    async def _process_internal(self, d: Datapoint):
        src_value = self.get_prop(row, self.src)
        self.set_prop(row, self.dst, src_value)
        return row
