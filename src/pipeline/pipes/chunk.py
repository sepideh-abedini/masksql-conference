from src.pipeline.pipes.utils.assign_chunk_id import AssignChunkId
from src.pipeline.pipes.utils.print_datapoint import PrintDatapoint

STAGES = [
    PrintDatapoint,
    AssignChunkId
]
