from src.pipeline.pipes.schema.add_schema import AddSchema
from src.pipeline.pipes.schema.add_schema_items import AddSchemaItems
from src.pipeline.pipes.schema.detect_values import DetectValues
from src.pipeline.pipes.utils.mask_debugger import MaskDebugger
from src.pipeline.pipes.utils.snapshot import Snapshot

STAGES = [
    AddSchema,
    AddSchemaItems,
    MaskDebugger,
    DetectValues,
    # LinkValues,
    # LinkSchema,
    # LinkExplicitRefs
    Snapshot,
]
