from src.pipeline.pipes.covered.add_schema import AddSchema
from src.pipeline.pipes.covered.detect_values import DetectValues
from src.pipeline.pipes.experimental.add_concrete_sql import AddConcreteSql
from src.pipeline.pipes.experimental.add_filtered_schema import AddFilteredSchema
from src.pipeline.pipes.experimental.add_resd import AddResd
from src.pipeline.pipes.experimental.copy_field import copy_from_input
from src.pipeline.pipes.experimental.copy_schema_links import CopySchemaLinks
from src.pipeline.pipes.experimental.copy_schema_links_from_input import CopySchemaLinksFromGold
from src.pipeline.pipes.experimental.fix_invalid_col_refs import FixInvalidColumnReferences
from src.pipeline.pipes.experimental.match_literals import MatchLiteralsWithQuestion
from src.pipeline.pipes.experimental.rank_schema_resd import RankSchemaResd
from src.pipeline.pipes.new.add_schema_items import AddSchemaItems
from src.pipeline.pipes.new.add_symb_schema import AddSymbolicSchema
from src.pipeline.pipes.new.calc_exec_acc import CalcExecAcc
from src.pipeline.pipes.new.det_mask import AddSymbolicQuestion
from src.pipeline.pipes.new.exec_conc_sql import ExecuteConcreteSql
from src.pipeline.pipes.new.gen_masked_sql import GenerateSymbolicSql
from src.pipeline.pipes.new.link_db_id import LinkDbId
from src.pipeline.pipes.new.link_explicit_refs import LinkExplicitRefs
from src.pipeline.pipes.new.link_schema import LinkSchema
from src.pipeline.pipes.new.repair_sql import RepairSQL
from src.pipeline.pipes.new.repair_symb_sql import RepairSymbolicSQL
from src.pipeline.pipes.new.symb_table import AddSymbolTable
from src.pipeline.pipes.new.value_links import LinkValues
from src.pipeline.pipes.utils.snapshot import Snapshot

STAGES = [
    AddResd,
    RankSchemaResd,
    AddFilteredSchema,
    # AddSchema,
    # AddSchemaItems,
    # DetectValues,
    # LinkValues,
    # LinkSchema,
    # copy_from_input("gold_schema_links", "schema_links"),
    # copy_from_input("gold_value_links", "value_links"),
    # CopySchemaLinks,
    # LinkExplicitRefs,
    CopySchemaLinksFromGold,
    LinkDbId,
    # Padder,
    AddSymbolTable,
    AddSymbolicSchema,
    AddSymbolicQuestion,
    GenerateSymbolicSql,
    RepairSymbolicSQL,
    AddConcreteSql,
    ExecuteConcreteSql,
    RepairSQL,
    FixInvalidColumnReferences,
    MatchLiteralsWithQuestion,
    CalcExecAcc,
    Snapshot
]
