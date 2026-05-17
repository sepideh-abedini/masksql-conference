from typing import Dict, Any

from src.conf.expr_conf_tpl import ExperimentConfig
from src.db.parser import iterate_scopes, fix_inconsistent_column_names
from src.db.schema_repo import DatabaseSchema
from src.pipeline.stage import PipelineStage, requires, provides
from src.store.dp_repo import Datapoint
from loguru import logger


@requires({'pred_sql', 'db_schema'})
@provides({'pred_sql'})
class FixInvalidColumnReferences(PipelineStage):

    def __init__(self, conf: ExperimentConfig):
        super().__init__(conf)

    async def _process_internal(self, d: Datapoint) -> Dict[str, Any]:
        row = d.state
        pred_sql = row.pred_sql
        schema = DatabaseSchema.from_yaml(row.db_schema)
        try:
            pred_sql = iterate_scopes(pred_sql, schema)
        except Exception as e:
            logger.debug(f"Failed to fix col references: {e}")
        try:
            pred_sql = fix_inconsistent_column_names(pred_sql, row.schema_items)
        except Exception as e:
            logger.debug(f"Failed to fix col references: {e}")

        return {'pred_sql': pred_sql}
