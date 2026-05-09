from src.pipeline.pipes.covered.add_schema import AddSchema
from src.pipeline.pipes.covered.detect_values import DetectValues
from src.pipeline.pipes.new.add_schema_items import AddSchemaItems
from src.pipeline.pipes.new.exec_conc_sql import ExecuteConcreteSql
from src.pipeline.pipes.new.link_explicit_refs import LinkExplicitRefs
from src.pipeline.pipes.new.link_schema import LinkSchema
from src.pipeline.pipes.new.value_links import LinkValues
from src.pipeline.pipes.new.link_db_id import LinkDbId
from src.pipeline.pipes.new.pad_step import Padder
from src.pipeline.pipes.new.symb_table import AddSymbolTable
from src.pipeline.pipes.new.add_symb_schema import AddSymbolicSchema
from src.pipeline.pipes.new.det_mask import AddSymbolicQuestion
from src.pipeline.pipes.new.gen_masked_sql import GenerateSymbolicSql
from src.pipeline.pipes.new.repair_symb_sql import RepairSymbolicSQL
from src.pipeline.pipes.new.unmask import AddConcreteSql
from src.pipeline.pipes.new.repair_sql import RepairSQL
from src.pipeline.pipes.new.calc_exec_acc import CalcExecAcc
from src.pipeline.pipes.utils.snapshot import Snapshot

STAGES = [
    AddSchema,
    AddSchemaItems,
    DetectValues,
    LinkValues,
    LinkSchema,
    LinkExplicitRefs,
    LinkDbId,
    Padder,
    AddSymbolTable,
    AddSymbolicSchema,
    AddSymbolicQuestion,
    GenerateSymbolicSql,
    RepairSymbolicSQL,
    AddConcreteSql,
    ExecuteConcreteSql,
    RepairSQL,
    CalcExecAcc,
    Snapshot
]
