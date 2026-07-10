from src.pipeline.pipes.covered.detect_values import DetectValues
from src.pipeline.pipes.experimental.add_filtered_schema import AddFilteredSchema
from src.pipeline.pipes.experimental.add_filtered_schema_slm import AddFilteredSchemaSlm
from src.pipeline.pipes.experimental.add_resd import AddResd
from src.pipeline.pipes.experimental.copy_field import copy_from_state
from src.pipeline.pipes.experimental.rank_schema_resd import RankSchemaResd
from src.pipeline.pipes.experimental.save_schema_links import SaveSchemaLinks
from src.pipeline.pipes.experimental.slm_table_filter import SlmTableFilter
from src.pipeline.pipes.new.value_links import LinkValues
from src.pipeline.pipes.schema.link_schema import LinkSchema

STAGES = [
    AddResd,
    RankSchemaResd,
    AddFilteredSchema,
    #####################################
    SlmTableFilter,
    # copy_from_state('extra_join_tables', 'filtered_extra_join_tables'),
    AddFilteredSchemaSlm,
    # copy_from_state('filtered_db_schema', 'db_schema'),
    #####################################
    # DetectValues,
    # LinkValues,
    # LinkSchema,
    # SaveSchemaLinks
]
