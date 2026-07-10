from src.pipeline.dummy_stages import Stage1, Stage2, Stage3

STAGES = [
    # add_schema_step,
    # linking_step,
    # LimitJson(),
    # Counter(),
    # *pad_step,
    # mask_step,
    # GenerateSymbolicSql("symbolic", model=conf.models.sql_model),
    # CopyTransformer("symbolic.sql", "symbolic.repaired_sql"),
    # RepairSymbolicSQL('symbolic', model=conf.models.sql_model),
    # AddConcreteSql(),  # V1
    # ExecuteConcreteSql(conf.db_dir),
    # LimitJson(),
    # RepairSQL('pred_sql', model=conf.models.repair_model),  # V2
    # # OPEN: [
    # FixInvalidColumnReferences('pred_sql'),
    # MatchLiteralsWithQuestion(),
    # exec_step,
    # FixLiterals(conf.db_dir),
    # FixDuplicates("pred_sql", model=conf.models.repair_model, force=FORCE_SLM_REPAIRS),  # V3
    # FinalFix(),
    # FixInvalidColumnReferences('pred_sql'),
    # # exec_step,
    # PickSql('pred_sql', model=conf.models.repair_model, force=FORCE_SLM_REPAIRS),
    # FixInvalidColumnReferences('pred_sql'),
    # MatchLiteralsWithQuestion(),
    # # exec_step,
    # FixLiterals(conf.db_dir),
    # FixDuplicates("pred_sql", model=conf.models.repair_model, force=FORCE_SLM_REPAIRS),
    # FinalFix(),
    # FixInvalidColumnReferences('pred_sql'),
    # exec_step,
]
