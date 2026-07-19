from src.pipeline.pipes.attack.schema_attack_data import SchemaAttack
from src.pipeline.pipes.experimental.construct_sql import ConstructSql
from src.pipeline.pipes.experimental.copy_field import copy_from_state
from src.pipeline.pipes.experimental.copy_pre_schema_link_data import CopyPreSchemaLinkData
from src.pipeline.pipes.experimental.copy_schema_links import CopySchemaLinks
from src.pipeline.pipes.experimental.gen_masked_instructions_extra import GenerateSymbolicInstructionsExtra
from src.pipeline.pipes.experimental.llm_join_hints import LlmJoinHint
from src.pipeline.pipes.new.add_distinct import AddDistinct
from src.pipeline.pipes.new.calc_exec_acc import CalcExecAcc
from src.pipeline.pipes.new.exec_conc_sql import ExecuteConcreteSql
from src.pipeline.pipes.new.link_db_id import LinkDbId
from src.pipeline.pipes.new.link_explicit_refs import LinkExplicitRefs
from src.pipeline.pipes.new.pad_step import Padder
from src.pipeline.pipes.new.repair_sql import RepairSQL, PickSql
from src.pipeline.pipes.new.unmask import UnmaskInstructions
from src.pipeline.pipes.utils.snapshot import Snapshot
from src.pipeline.pipes.workshop_steps.add_sym_question_workshop import AddSymbolicQuestionWorkshop
from src.pipeline.pipes.workshop_steps.add_symb_schema_workshop import AddSymbolicSchemaWorkshop
from src.pipeline.tmp_stages.symb_table_rand import AddSymbolTableRand

STAGES = [
    CopyPreSchemaLinkData,
    LinkExplicitRefs,
    LinkDbId,
    #####################################
    Padder,
    copy_from_state('padded_db_schema', 'db_schema'),
    #####################################
    AddSymbolTableRand,
    AddSymbolicSchemaWorkshop,
    AddSymbolicQuestionWorkshop,
    ####################################
    LlmJoinHint,
    #####################################
    GenerateSymbolicInstructionsExtra,
    UnmaskInstructions,
    #####################################
    copy_from_state('orig_db_schema', 'db_schema'),
    #####################################
    ConstructSql,
    copy_from_state('concrete_sql', 'local_sql'),
    #####################################
    ExecuteConcreteSql,
    RepairSQL,
    AddDistinct,
    PickSql,
    CalcExecAcc,
    SchemaAttack,
]
