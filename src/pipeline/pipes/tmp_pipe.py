from src.pipeline.pipes.attack.schema_attack_data import SchemaAttack
from src.pipeline.pipes.experimental.add_filtered_schema import AddFilteredSchema
from src.pipeline.pipes.experimental.add_filtered_schema_slm import AddFilteredSchemaSlm
from src.pipeline.pipes.experimental.add_resd import AddResd
from src.pipeline.pipes.experimental.construct_sql import ConstructSql
from src.pipeline.pipes.experimental.construct_sql_noq import ConstructSqlNoQuestion
from src.pipeline.pipes.experimental.copy_field import copy_from_state, constant_fill
from src.pipeline.pipes.experimental.copy_schema_links import CopySchemaLinks
from src.pipeline.pipes.experimental.fix_eq_literals import FixEqLiterals
from src.pipeline.pipes.experimental.fix_invalid_col_refs import FixInvalidColumnReferences
from src.pipeline.pipes.experimental.gen_masked_instructions_extra import GenerateSymbolicInstructionsExtra
from src.pipeline.pipes.experimental.llm_join_hints import LlmJoinHint
from src.pipeline.pipes.experimental.match_literals import MatchLiteralsWithQuestion
from src.pipeline.pipes.experimental.rank_schema_resd import RankSchemaResd
from src.pipeline.pipes.experimental.slm_table_filter import SlmTableFilter
from src.pipeline.pipes.new.add_distinct import AddDistinct
from src.pipeline.pipes.new.add_symb_schema import AddSymbolicSchema
from src.pipeline.pipes.new.calc_exec_acc import CalcExecAcc
from src.pipeline.pipes.new.det_mask import AddSymbolicQuestion
from src.pipeline.pipes.new.exec_conc_sql import ExecuteConcreteSql
from src.pipeline.pipes.new.link_db_id import LinkDbId
from src.pipeline.pipes.new.link_explicit_refs import LinkExplicitRefs
from src.pipeline.pipes.new.pad_step import Padder
from src.pipeline.pipes.new.repair_sql import RepairSQL, PickSql
from src.pipeline.pipes.new.symb_table import AddSymbolTable
from src.pipeline.pipes.new.unmask import UnmaskInstructions
from src.pipeline.pipes.utils.snapshot import Snapshot
from src.pipeline.pipes.workshop_steps.add_sym_question_workshop import AddSymbolicQuestionWorkshop
from src.pipeline.pipes.workshop_steps.add_symb_schema_workshop import AddSymbolicSchemaWorkshop
from src.pipeline.tmp_stages.symb_table_rand import AddSymbolTableRand

STAGES = [
    AddResd,
    RankSchemaResd,
    AddFilteredSchema,
    #####################################
    SlmTableFilter,
    # copy_from_state('extra_join_tables', 'filtered_extra_join_tables'),
    AddFilteredSchemaSlm,
    copy_from_state('filtered_db_schema', 'db_schema'),
    #####################################
    # DetectValues,
    # LinkValues,
    CopySchemaLinks,
    LinkExplicitRefs,
    LinkDbId,
    # constant_fill('db_id_refs', []),
    # copy_from_input('gold_value_links', 'value_links'),
    # copy_from_input('gold_schema_links', 'schema_links'),
    #####################################
    Padder,
    copy_from_state('padded_db_schema', 'db_schema'),
    #####################################
    # AddSymbolTable,
    AddSymbolTableRand,
    # AddSymbolicSchema,
    # AddSymbolicQuestion,
    AddSymbolicSchemaWorkshop,
    AddSymbolicQuestionWorkshop,
    # AddSymbolicQuestion,
    ####################################
    LlmJoinHint,
    # constant_fill("symbolic_join_hint", ""),
    # GenerateSymbolicSql,
    # AddConcreteSqlWorkshop,
    # copy_from_state('concrete_sql', 'local_sql'),
    #####################################
    # unmask_symbolic_output("symbolic_join_hint", "join_hint"),
    GenerateSymbolicInstructionsExtra,
    UnmaskInstructions,
    #####################################
    copy_from_state('orig_db_schema', 'db_schema'),
    #####################################
    ConstructSql,
    # ConstructSqlNoQuestion,
    # copy_from_state('local_sql', 'concrete_sql'),
    copy_from_state('concrete_sql', 'local_sql'),
    #####################################
    ExecuteConcreteSql,
    RepairSQL,
    # FixInvalidColumnReferences,
    # copy_from_state('repair_sql', 'repair_sql'),
    # MatchLiteralsWithQuestion,
    # copy_from_state('repair_sql', 'repair_sql'),
    # FixEqLiterals,
    # copy_from_state('repair_sql', 'repair_sql'),
    AddDistinct,
    # copy_from_state('repair_sql', 'distinct_sql'),
    PickSql,
    # Snapshot
    # copy_from_state('repair_sql', 'pred_sql'),
    # copy_from_input('question', 'pre_sql'),
    CalcExecAcc,
    SchemaAttack,
    Snapshot
    # CalcExecAccConc
]
