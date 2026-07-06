from src.pipeline.pipes.covered.detect_values import DetectValues
from src.pipeline.pipes.experimental.add_filtered_schema import AddFilteredSchema
from src.pipeline.pipes.experimental.add_resd import AddResd
from src.pipeline.pipes.experimental.copy_field import copy_from_state, copy_from_input
from src.pipeline.pipes.experimental.rank_schema_resd import RankSchemaResd
from src.pipeline.pipes.new.calc_exec_acc import CalcExecAcc
from src.pipeline.pipes.new.exec_conc_sql import ExecuteConcreteSql
from src.pipeline.pipes.new.gen_masked_sql import GenerateSymbolicSql
from src.pipeline.pipes.new.link_schema import LinkSchema
from src.pipeline.pipes.new.repair_sql import RepairSQL
from src.pipeline.pipes.new.repair_symb_sql import RepairSymbolicSQL
from src.pipeline.pipes.new.symb_table import AddSymbolTable
from src.pipeline.pipes.new.value_links import LinkValues
from src.pipeline.pipes.workshop_steps.add_concrete_sql_workshop import AddConcreteSqlWorkshop
from src.pipeline.pipes.workshop_steps.add_sym_question_workshop import AddSymbolicQuestionWorkshop
from src.pipeline.pipes.workshop_steps.add_symb_schema_workshop import AddSymbolicSchemaWorkshop

STAGES = [
    AddResd,
    RankSchemaResd,
    AddFilteredSchema,
    # DetectValues,
    # LinkValues,
    # LinkSchema,
    copy_from_input('gold_value_links', 'value_links'),
    copy_from_input('gold_schema_links', 'schema_links'),
    AddSymbolTable,
    AddSymbolicSchemaWorkshop,
    AddSymbolicQuestionWorkshop,
    GenerateSymbolicSql,
    # copy_from_state('symbolic_sql', 'repaired_symbolic_sql'),
    RepairSymbolicSQL,
    AddConcreteSqlWorkshop,
    ExecuteConcreteSql,
    RepairSQL,
    copy_from_state('repair_sql', 'pred_sql'),
    CalcExecAcc
]
