from loguru import logger

from src.conf.expr_conf_tpl import ExperimentConfig
from src.pipeline.pipes.experimental.full_rea import FullRelaxedExecAcc, StrictExecAcc
from src.pipeline.stage import requires, PipelineStage, StateUpdate, provides
from src.store.dp_repo import Datapoint


@requires({'pred_sql'})
@provides({'rea'})
class FullRelaxedExecAccV3(PipelineStage):
    def __init__(self, conf: ExperimentConfig):
        super().__init__(conf)
        self.rea = FullRelaxedExecAcc(conf.database_dir)
        self.ea = StrictExecAcc(conf.database_dir)

    async def _process_internal_single(self, d: Datapoint) -> StateUpdate:
        gold = d.input.query
        db_id = d.input.db_id
        row = d.state
        pred = row.pred_sql
        try:
            ea = self.ea.calc(gold, pred, db_id)
            if ea == 1:
                rea = 1
            else:
                rea = self.rea.calc(gold, pred, db_id)
            return {
                'rea': rea,
            }
        except Exception as e:
            logger.info(f"{row['idx']}:{e}")
            raise e
