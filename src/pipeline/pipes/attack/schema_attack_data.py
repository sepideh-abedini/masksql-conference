from typing import Dict, Any

from src.conf.expr_conf_tpl import ExperimentConfig
from src.pipeline.stage import PipelineStage
from src.store.dp_repo_new import Datapoint


class SchemaAttack(PipelineStage):
    batches: dict[int, list[Datapoint]]

    def __init__(self, conf: ExperimentConfig):
        super().__init__(conf)
        self.batches = dict()
        self.batch_size = 4

    async def _process_internal_single(self, d: Datapoint) -> Dict[str, Any]:
        batch_idx = d.order // self.batch_size
        if batch_idx not in self.batches:
            self.batches[batch_idx] = []
        batch = self.batches[batch_idx]
        batch.append(d)
        if len(batch) == self.batch_size:
            print(f"batch complete: {batch_idx}, {len(batch)}")
        return dict()
