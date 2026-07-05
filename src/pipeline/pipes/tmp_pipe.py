from src.pipeline.pipes.experimental.add_filtered_schema import AddFilteredSchema
from src.pipeline.pipes.experimental.add_resd import AddResd
from src.pipeline.pipes.experimental.copy_field import copy_from_state, copy_from_input
from src.pipeline.pipes.experimental.rank_schema_resd import RankSchemaResd

STAGES = [
    AddResd,
    RankSchemaResd,
    AddFilteredSchema,
    copy_from_input('gold_value_links', 'values', lambda x: x.keys()),
]
