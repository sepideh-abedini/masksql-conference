from src.pipeline.pipes.covered.detect_values import DetectValues
from src.pipeline.pipes.experimental.add_filtered_schema import AddFilteredSchema
from src.pipeline.pipes.experimental.add_resd import AddResd
from src.pipeline.pipes.experimental.rank_schema_resd import RankSchemaResd
from src.pipeline.pipes.new.add_concrete_sql import AddConcreteSql
from src.pipeline.pipes.new.add_symb_schema import AddSymbolicSchema
from src.pipeline.pipes.new.calc_exec_acc import CalcExecAcc
from src.pipeline.pipes.new.det_mask import AddSymbolicQuestion
from src.pipeline.pipes.new.exec_conc_sql import ExecuteConcreteSql
from src.pipeline.pipes.new.gen_masked_sql import GenerateSymbolicSql
from src.pipeline.pipes.new.link_db_id import LinkDbId
from src.pipeline.pipes.new.link_schema import LinkSchema
from src.pipeline.pipes.new.repair_sql import RepairSQL
from src.pipeline.pipes.new.repair_symb_sql import RepairSymbolicSQL
from src.pipeline.pipes.new.symb_table import AddSymbolTable
from src.pipeline.pipes.new.value_links import LinkValues
from src.pipeline.pipes.utils.snapshot import Snapshot
from src.pipeline.pipes.workshop_steps.add_concrete_sql_workshop import AddConcreteSqlWorkshop
from src.pipeline.pipes.workshop_steps.add_sym_question_workshop import AddSymbolicQuestionWorkshop
from src.pipeline.pipes.workshop_steps.add_symb_schema_workshop import AddSymbolicSchemaWorkshop

STAGES = [
    AddResd,
    RankSchemaResd,
    AddFilteredSchema,
    DetectValues,
    LinkValues,
    LinkSchema,
    AddSymbolTable,
    AddSymbolicSchemaWorkshop,
    AddSymbolicQuestionWorkshop,
    GenerateSymbolicSql,
    RepairSymbolicSQL,
    AddConcreteSqlWorkshop,
    ExecuteConcreteSql,
    RepairSQL,
    CalcExecAcc,
    Snapshot
]
