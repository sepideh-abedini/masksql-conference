from src.pipeline.pipes.covered.detect_values import DetectValues
from src.pipeline.pipes.experimental.add_filtered_schema import AddFilteredSchema
from src.pipeline.pipes.experimental.add_filtered_schema_slm import AddFilteredSchemaSlm
from src.pipeline.pipes.experimental.add_resd import AddResd
from src.pipeline.pipes.experimental.construct_sql import ConstructSql
from src.pipeline.pipes.experimental.construct_sql_noq import ConstructSqlNoQuestion
from src.pipeline.pipes.experimental.copy_field import copy_from_state, copy_from_input
from src.pipeline.pipes.experimental.fix_eq_literals import FixEqLiterals
from src.pipeline.pipes.experimental.fix_invalid_col_refs import FixInvalidColumnReferences
from src.pipeline.pipes.experimental.gen_masked_instructions_extra import GenerateSymbolicInstructionsExtra
from src.pipeline.pipes.experimental.llm_join_hints import LlmJoinHint
from src.pipeline.pipes.experimental.match_literals import MatchLiteralsWithQuestion
from src.pipeline.pipes.experimental.rank_schema_resd import RankSchemaResd
from src.pipeline.pipes.experimental.slm_table_filter import SlmTableFilter
from src.pipeline.pipes.new.add_distinct import AddDistinct
from src.pipeline.pipes.new.calc_exec_acc import CalcExecAcc
from src.pipeline.pipes.new.calc_exec_acc_conc import CalcExecAccConc
from src.pipeline.pipes.new.exec_conc_sql import ExecuteConcreteSql
from src.pipeline.pipes.new.repair_sql import RepairSQL, PickSql
from src.pipeline.pipes.new.symb_table import AddSymbolTable
from src.pipeline.pipes.new.unmask import UnmaskInstructions
from src.pipeline.pipes.new.unmask_symbolic_output import unmask_symbolic_output
from src.pipeline.pipes.utils.snapshot import Snapshot
from src.pipeline.pipes.workshop_steps.add_sym_question_workshop import AddSymbolicQuestionWorkshop
from src.pipeline.pipes.workshop_steps.add_symb_schema_workshop import AddSymbolicSchemaWorkshop

STAGES = [
    AddResd,
    RankSchemaResd,
    AddFilteredSchema,
    #####################################
    SlmTableFilter,
    AddFilteredSchemaSlm,
    copy_from_state('filtered_db_schema', 'db_schema'),
    #####################################
    # DetectValues,
    # LinkValues,
    # LinkSchema,
    #####################################
    copy_from_input('gold_value_links', 'value_links'),
    copy_from_input('gold_schema_links', 'schema_links'),
    #####################################
    # LinkExplicitRefs,
    # LinkDbId,
    AddSymbolTable,
    # AddSymbolicSchemaAndQuestion,
    AddSymbolicSchemaWorkshop,
    AddSymbolicQuestionWorkshop,
    #####################################
    # MaskedSlmSqlGen,
    # AddConcreteSqlWorkshop,
    #####################################
    # GenerateSymbolicSql,
    # RepairSymbolicSQL,
    # AddConcreteSqlWorkshop,
    #####################################
    LlmJoinHint,
    unmask_symbolic_output("symbolic_join_hint", "join_hint"),
    GenerateSymbolicInstructionsExtra,
    # copy_from_state('symbolic_sql_instructions', 'repaired_symbolic_sql_instructions'),
    # RepairSymbolicInstructions,
    UnmaskInstructions,
    ConstructSql,
    ConstructSqlNoQuestion,
    #####################################
    ExecuteConcreteSql,
    RepairSQL,
    # TmpSlm,
    # copy_from_state('pred_sql', 'local_sql'),
    FixInvalidColumnReferences,
    MatchLiteralsWithQuestion,
    FixEqLiterals,
    AddDistinct,
    # FixDuplicates,
    # copy_from_state('pred_sql', 'dup_fixed'),
    PickSql,
    CalcExecAcc,
    CalcExecAccConc,
    Snapshot,
    # AnalyzeStep,
    # DebugStep
]
