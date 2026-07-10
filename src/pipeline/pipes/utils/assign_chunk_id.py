from typing import Dict, Any

from src.conf.expr_conf_tpl import ExperimentConfig
from src.pipeline.stage import PipelineStage
from src.store.dp_repo import Datapoint, DatapointRepository
from src.store.conf_repo import ConfigRepository
from loguru import logger

CHUNK_SIZE = 5


class AssignChunkId(PipelineStage):
    def __init__(self, conf: ExperimentConfig):
        super().__init__(conf)
        self.data_repo = DatapointRepository()
        self.conf_repo = ConfigRepository()
        self.chunks = dict()

    async def _process_internal_single(self, d: Datapoint) -> Dict[str, Any]:
        conf = self.conf_repo.get_dp_conf(d)
        total_dps = len(conf.dp_ids)
        assert total_dps > 0
        last_chunk_size = total_dps % CHUNK_SIZE or CHUNK_SIZE
        last_chunk = (total_dps - 1) // CHUNK_SIZE
        chunk_idx = d.order // CHUNK_SIZE
        if chunk_idx not in self.chunks:
            self.chunks[chunk_idx] = []
        self.chunks[chunk_idx].append(d)

        assert len(self.chunks[chunk_idx]) <= CHUNK_SIZE

        chunk_size = len(self.chunks[chunk_idx])

        if chunk_size == CHUNK_SIZE or (chunk_idx == last_chunk and chunk_size == last_chunk_size):
            logger.info(f"Chunk {chunk_idx} is ready")
        # order = d.order
        # print(conf.idx)
        return {}
