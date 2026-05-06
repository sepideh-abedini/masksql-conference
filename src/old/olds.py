from src.old.add_symb_question_preempt import AddSymbolicQuestionPreempt
from src.old.add_symb_schema import AddSymbolicSchema
from src.old.attack import AddInferenceAttackDict
from src.old.det_mask import AddSymbolicQuestion
from src.old.exec_acc import CalcExecAcc
from src.old.exec_conc_sql import ExecuteConcreteSql
from src.old.explicit_linker import LinkExplicitRefs
from src.old.gen_masked_sql import GenerateSymbolicSql
from src.old.link_db_id import LinkDbId
from src.old.link_schema import LinkSchema
from src.old.pad_step import Padder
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
    DetectValues("values", model=schema_link_model),
    LinkValues("value_links", model=schema_link_model),
    LinkSchema("schema_links", model=schema_link_model),
    LinkExplicitRefs(conf.tables_path),
    LinkDbId(),
    AddSymbolTable(conf.tables_path),
    AddSymbolicSchema(conf.tables_path),
    AddSymbolicQuestion(),
    AddInferenceAttackDict("attack_dict", model=conf.models.attack_model),
    Counter(),
    LinkDbId(),
    AddSymbolTablePreempt(conf.tables_path, encryption, conf.params),
    AddSymbolicSchema(conf.tables_path),
    AddSymbolicQuestionPreempt(encryption, conf.params),
    Padder(conf.tables_path, conf.get_extra_path(f"schemas_{num_schemas}")),
    CalcExecAcc(conf.db_dir),
    GenerateSymbolicSql("symbolic", model=conf.models.sql_model),
    RepairSymbolicSQL('symbolic', model=conf.models.sql_model),
    AddConcreteSql(),  # V1
    ExecuteConcreteSql(conf.db_dir),
    CalcExecAcc(conf.db_dir),
]
