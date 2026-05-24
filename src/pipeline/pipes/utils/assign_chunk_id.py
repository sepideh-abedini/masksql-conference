from typing import Dict, Any

from src.conf.expr_conf_tpl import ExperimentConfig
from src.pipeline.stage import PipelineStage
from src.store.dp_repo import Datapoint


class AssignChunkId(PipelineStage):
    def __init__(self, conf: ExperimentConfig):
        super().__init__(conf)

    async def _process_internal(self, d: Datapoint) -> Dict[str, Any]:
        pass
