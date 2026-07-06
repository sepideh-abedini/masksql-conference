from typing import Dict, Any

from src.conf.expr_conf_tpl import ExperimentConfig
from src.db.parser import iterate_scopes, fix_inconsistent_column_names
from src.db.schema_repo import DatabaseSchema
from src.pipeline.stage import PipelineStage, requires, provides
from src.store.dp_repo import Datapoint
from loguru import logger


@requires({'repair_sql', 'db_schema'})
@provides({'repair_sql'})
class FixInvalidColumnReferences(PipelineStage):

    def __init__(self, conf: ExperimentConfig):
        super().__init__(conf)

    async def _process_internal_single(self, d: Datapoint) -> Dict[str, Any]:
        row = d.state
        repair_sql = row.repair_sql
        schema = DatabaseSchema.from_yaml(row.db_schema)
        try:
            repair_sql = iterate_scopes(repair_sql, schema)
        except Exception as e:
            logger.debug(f"Failed to fix col references: {e}")
        try:
            repair_sql = fix_inconsistent_column_names(repair_sql, row.schema_items)
        except Exception as e:
            logger.debug(f"Failed to fix col references: {e}")

        return {'repair_sql': repair_sql}
