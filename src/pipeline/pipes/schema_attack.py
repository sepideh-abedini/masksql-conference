from src.pipeline.pipes.experimental.add_filtered_schema import AddFilteredSchema
from src.pipeline.pipes.experimental.add_resd import AddResd
from src.pipeline.pipes.experimental.rank_schema_resd import RankSchemaResd
from src.pipeline.pipes.utils.batch_step import SimplePromptBatch

STAGES = [
    AddResd,
    RankSchemaResd,
    AddFilteredSchema,
    SimplePromptBatch
]
