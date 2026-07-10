from loguru import logger

from src.conf.expr_conf_tpl import ExperimentConfig
from src.pipeline.stage import PipelineStage, requires, StateUpdate
from src.store.dp_repo import Datapoint


@requires({'pred_sql', 'concrete_sql'})
class DebugStep(PipelineStage):
    def __init__(self, conf: ExperimentConfig):
        super().__init__(conf)

    async def _process_internal_single(self, d: Datapoint) -> StateUpdate:
        logger.info("\n\n\n" + "-" * 100)
        logger.info(f"IDX: {d.input.idx}")
        logger.info(f"DBID: {d.input.db_id}")
        logger.info(f"Question: {d.input.question}")
        logger.info("-" * 100)
        logger.info("#" * 100 + "\n\n\n")
        return dict()
