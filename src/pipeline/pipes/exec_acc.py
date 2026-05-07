from src.old.add_symb_schema import AddSymbolicSchema
from src.old.attack import AddInferenceAttackDict
from src.old.det_mask import AddSymbolicQuestion
from src.old.explicit_linker import LinkExplicitRefs
from src.old.gen_masked_sql import GenerateSymbolicSql
from src.old.link_db_id import LinkDbId
from src.old.link_schema import LinkSchema
from src.old.repair_symb_sql import RepairSymbolicSQL
from src.old.symb_table import AddSymbolTable
from src.old.unmask import AddConcreteSql
from src.old.value_links import LinkValues
from src.pipeline.pipes.schema.add_schema import AddSchema
from src.pipeline.pipes.schema.add_schema_items import AddSchemaItems
from src.pipeline.pipes.schema.detect_values import DetectValues
from src.pipeline.pipes.utils.mask_debugger import MaskDebugger
from src.pipeline.pipes.utils.snapshot import Snapshot

STAGES = [
    AddSchema,
    AddSchemaItems,
    DetectValues,
    LinkValues,
    LinkSchema,
    LinkExplicitRefs,
    LinkDbId,
    Snapshot,
    AddSymbolTable,
    AddSymbolicSchema,
    AddSymbolicQuestion,
    # AddInferenceAttackDict,
    GenerateSymbolicSql,
    RepairSymbolicSQL,
    AddConcreteSql,
    # MaskDebugger
]
