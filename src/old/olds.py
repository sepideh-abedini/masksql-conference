from src.old.add_symb_question_preempt import AddSymbolicQuestionPreempt
from src.old.add_symb_schema import AddSymbolicSchema
from src.old.analyze_refs import MatchLiteralsWithQuestion, FixInvalidColumnReferences
from src.old.attack import AddInferenceAttackDict
from src.old.det_mask import AddSymbolicQuestion
from src.old.exec_acc import CalcExecAcc
from src.old.exec_conc_sql import ExecuteConcreteSql
from src.old.explicit_linker import LinkExplicitRefs
from src.old.final_fix import FinalFix
from src.old.fix_dups import FixDuplicates
from src.old.fix_literals import FixLiterals
from src.old.gen_masked_sql import GenerateSymbolicSql
from src.old.link_db_id import LinkDbId
from src.old.link_schema import LinkSchema
from src.old.pad_step import Padder
from src.old.repair_sql import RepairSQL, PickSql
from src.old.repair_symb_sql import RepairSymbolicSQL
from src.old.symb_table import AddSymbolTable
from src.old.symb_table_preempt import AddSymbolTablePreempt
from src.old.unmask import AddConcreteSql
from src.old.utility_steps import Counter
from src.old.value_links import LinkValues
from src.pipeline.pipes.schema.detect_values import DetectValues

OLD_STEPS = [
    DetectValues("values", model=conf.models.schema_model),
    LinkValues("value_links", model=conf.models.schema_model),
    LinkSchema("schema_links", model=schema_link_model),
    LinkExplicitRefs(conf.tables_path),
    LinkDbId(),
    AddSymbolTable(conf.tables_path),
    AddSymbolicSchema(conf.tables_path),
    AddSymbolicQuestion(),
    AddInferenceAttackDict("attack_dict", model=conf.models.attack_model),
    Counter(),
    LinkDbId(),
    Padder(conf.tables_path, conf.get_extra_path(f"schemas_{num_schemas}")),
    CalcExecAcc(conf.db_dir),
    GenerateSymbolicSql("symbolic", model=conf.models.sql_model),
    RepairSymbolicSQL('symbolic', model=conf.models.sql_model),
    AddConcreteSql(),  # V1
    ExecuteConcreteSql(conf.db_dir),
    RepairSQL('pred_sql', model=conf.models.repair_model),
    MatchLiteralsWithQuestion(),
    CalcExecAcc(conf.db_dir),
    FixLiterals(conf.db_dir),
    FixDuplicates("pred_sql", model=conf.models.repair_model, force=FORCE_SLM_REPAIRS),  # V3
    FinalFix(),
    FixInvalidColumnReferences('pred_sql'),
    PickSql('pred_sql', model=conf.models.repair_model, force=FORCE_SLM_REPAIRS),
    FixInvalidColumnReferences('pred_sql'),
    MatchLiteralsWithQuestion(),
    FixLiterals(conf.db_dir),
    FixDuplicates("pred_sql", model=conf.models.repair_model, force=FORCE_SLM_REPAIRS),
    FinalFix(),
    FixInvalidColumnReferences('pred_sql'),
]
