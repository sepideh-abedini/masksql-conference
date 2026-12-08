from loguru import logger

from src.conf.expr_conf_tpl import ExperimentConfig
from src.db.sqlite_facade import SqliteFacade
from src.pipeline.stage import PipelineStage, StateUpdate, requires, provides
from src.store.dp_repo_new import Datapoint


@requires({'concrete_sql'})
@provides({'pre_repair_acc', 'pre_repair_err', 'pre_repair_res'})
class ExecuteConcreteSql(PipelineStage):
    def __init__(self, conf: ExperimentConfig):
        super().__init__(conf)
        self.dbf = SqliteFacade(conf.database_dir)

    async def _process_internal_single(self, d: Datapoint) -> StateUpdate:
        row = d.state
        gold = d.input.query
        pred = row.concrete_sql
        db_id = d.input.db_id
        try:
            gold_res, _ = self.dbf.execute_with_timeout(db_id, gold, 10)
            pred_res, pred_err = self.dbf.execute_with_timeout(db_id, pred, 10)
            if gold_res == pred_res:
                acc = 1
            else:
                acc = 0
            if pred_res is not None and len(pred_res) > 5:
                logger.debug(f"Pred results was limited: original size = {len(pred_res)}")
                pred_res = pred_res[:5]
            if pred_err is None:
                pred_err = ""

            if pred_res is None and pred_err is not None:
                pred_res = []

            updates = {
                'pre_repair_acc': acc,
                'pre_repair_err': pred_err,
                'pre_repair_res': pred_res,
            }
            return updates
        except Exception as e:
            logger.info(f"Query execution failed!: {d.idx}")
            raise e
