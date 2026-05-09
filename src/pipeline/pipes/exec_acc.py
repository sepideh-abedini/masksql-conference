from src.pipeline.pipes.covered.add_schema import AddSchema
from src.pipeline.pipes.covered.detect_values import DetectValues
from src.pipeline.pipes.new.add_schema_items import AddSchemaItems

STAGES = [
    AddSchema,
    AddSchemaItems,
    DetectValues,
    # LinkValues,
    # LinkSchema,
    # LinkExplicitRefs,
    # LinkDbId,
    # Snapshot,
    # AddSymbolTable,
    # AddSymbolicSchema,
    # AddSymbolicQuestion,
    # AddInferenceAttackDict,
    # GenerateSymbolicSql,
    # RepairSymbolicSQL,
    # AddConcreteSql,
    # Padder
    # MaskDebugger
]
