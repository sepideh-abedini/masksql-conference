from loguru import logger

from src.conf.expr_conf_tpl import ExperimentConfig
from src.db.sqlite_facade import SqliteFacade
from src.pipeline.stage import PipelineStage, provides, requires, StateUpdate
from src.store.dp_repo import Datapoint

# FIXES:
# underscore to spaces
# CONC Correct
# Extra col
# no such column

skips = {"bird_174", "bird_1138"}


@requires({'pred_sql', 'concrete_sql'})
class DebugStep(PipelineStage):
    def __init__(self, conf: ExperimentConfig):
        super().__init__(conf)
        self.dbf = SqliteFacade(conf.database_dir)

    async def _process_internal_single(self, d: Datapoint) -> StateUpdate:
        row = d.state
        gold = d.input.query
        pred = row.pred_sql
        conc = row.concrete_sql
        db_id = d.input.db_id
        if row.exec_acc == 1:
            return dict()
        if d.input.idx in skips:
            return dict()
        gold_res, gold_err = self.dbf.execute_with_timeout(db_id, gold, 1)
        conc_res, conc_err = self.dbf.execute_with_timeout(db_id, conc, 1)
        pred_res, pred_err = self.dbf.execute_with_timeout(db_id, pred, 1)
        logger.info("\n\n\n" + "-" * 100)
        logger.info(f"IDX: {d.input.idx}")
        logger.info(f"DBID: {d.input.db_id}")
        logger.info(f"Question: {d.input.question}")
        logger.info("-" * 100)
        logger.info(f"Masked: {d.state.symbolic_question}")
        logger.info(f"Gold: {gold}")
        logger.info(f"Conc: {conc}")
        logger.info(f"Loca: {d.state.local_sql}")
        logger.info(f"Pred: {pred}")
        # logger.info("-" * 100)
        # logger.info(f"Analysis: {d.state.analysis}")
        # logger.info("-" * 100)
        # logger.info(f"Gold RES: {gold_res[:10] if gold_res is not None else gold_err}")
        # logger.info(f"Conc RES: {conc_res[:10] if conc_res is not None else conc_err}")
        # logger.info(f"Pred RES: {pred_res[:10] if pred_res is not None else pred_err}")
        # logger.info("-" * 100)
        # logger.info(f"Gold ERR: {gold_err}")
        # logger.info(f"Conc ERR: {conc_err}")
        # logger.info(f"Pred ERR: {pred_err}")
        logger.info("-" * 100)
        # logger.info(f"Symbolic Q: {row.symbolic_question}")
        # logger.info(f"Local SQL: {row.local_sql}")
        # logger.info(f"Local SQL: {row.symbolic_local_sql}")
        # logger.info(f"Instructions: {row.symbolic_sql_instructions}")
        # logger.info(f"Instructions: {row.sql_instructions}")
        logger.info("#" * 100 + "\n\n\n")
        return dict()
