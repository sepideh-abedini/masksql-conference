from src.pipeline.pipes.covered.detect_values import DetectValues
from src.pipeline.pipes.experimental.copy_pre_schema_link_data import CopyPreSchemaLinkData
from src.pipeline.pipes.experimental.save_schema_links import SaveSchemaLinks
from src.pipeline.pipes.new.value_links import LinkValues
from src.pipeline.pipes.schema.link_schema import LinkSchema

STAGES = [
    CopyPreSchemaLinkData,
    DetectValues,
    LinkValues,
    LinkSchema,
    SaveSchemaLinks
]
