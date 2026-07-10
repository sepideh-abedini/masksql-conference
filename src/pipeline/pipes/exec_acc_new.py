from src.pipeline.pipes.covered.detect_values import DetectValues
from src.pipeline.pipes.experimental.add_filtered_schema import AddFilteredSchema
from src.pipeline.pipes.experimental.add_resd import AddResd
from src.pipeline.pipes.experimental.add_symbolic_local_sql import AddSymbolicLocalSql
from src.pipeline.pipes.experimental.construct_sql import ConstructSql
from src.pipeline.pipes.experimental.copy_field import copy_from_state, constant_fill
from src.pipeline.pipes.experimental.copy_schema_links import CopySchemaLinks
from src.pipeline.pipes.experimental.fix_duplicates import FixDuplicates
from src.pipeline.pipes.experimental.fix_invalid_col_refs import FixInvalidColumnReferences
from src.pipeline.pipes.experimental.fix_literals import FixLiterals
from src.pipeline.pipes.experimental.gen_masked_sql_with_local_explain import GenerateSymbolicSqlWithLocalExplain
from src.pipeline.pipes.experimental.match_literals import MatchLiteralsWithQuestion
from src.pipeline.pipes.experimental.rank_schema_resd import RankSchemaResd
from src.pipeline.pipes.experimental.rea import FullRelaxedExecAccV3
from src.pipeline.pipes.experimental.slm_sql_gen import SlmSqlGen
from src.pipeline.pipes.new.add_symb_schema import AddSymbolicSchema
from src.pipeline.pipes.new.calc_exec_acc import CalcExecAcc
from src.pipeline.pipes.new.det_mask import AddSymbolicQuestion
from src.pipeline.pipes.new.exec_conc_sql import ExecuteConcreteSql
from src.pipeline.pipes.new.link_db_id import LinkDbId
from src.pipeline.pipes.new.link_explicit_refs import LinkExplicitRefs
from src.pipeline.pipes.new.link_schema import LinkSchema
from src.pipeline.pipes.new.pad_step import Padder
from src.pipeline.pipes.new.repair_sql import RepairSQL, PickSql
from src.pipeline.pipes.new.symb_table import AddSymbolTable
from src.pipeline.pipes.new.unmask import UnmaskInstructions
from src.pipeline.pipes.new.value_links import LinkValues
from src.pipeline.pipes.utils.snapshot import Snapshot

STAGES = [
    # AddSchema,
    # AddSchemaItems,
    AddResd,
    RankSchemaResd,
    AddFilteredSchema,
    DetectValues,
    LinkValues,
    LinkSchema,
    # CopySchemaLinksFromGold,
    # CopySchemaLinks,
    LinkExplicitRefs,
    LinkDbId,
    SlmSqlGen,
    # Padder,
    copy_from_state('db_schema', 'padded_db_schema'),
    AddSymbolTable,
    AddSymbolicSchema,
    AddSymbolicQuestion,
    # AddSymbolicLocalSql,
    GenerateSymbolicSqlWithLocalExplain,
    UnmaskInstructions,
    # copy_from_state('local_sql', 'sql_instructions'),
    ConstructSql,
    ExecuteConcreteSql,
    RepairSQL,
    CalcExecAcc,
    FixDuplicates,
    MatchLiteralsWithQuestion,
    FixLiterals,
    FixInvalidColumnReferences,
    PickSql,
    MatchLiteralsWithQuestion,
    FixLiterals,
    FixInvalidColumnReferences,
    CalcExecAcc,
    FullRelaxedExecAccV3,
    Snapshot,
    # DebugStep
]
