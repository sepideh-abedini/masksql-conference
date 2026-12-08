from typing import Dict

from loguru import logger
from sqlglot import parse_one, exp
from sqlglot.optimizer.qualify import qualify

from src.conf.expr_conf_tpl import ExperimentConfig
from src.db.schema_repo import DatabaseSchemaRepo
from src.pipeline.stage import PipelineStage, provides, requires, StateUpdate
from src.store.dp_repo_new import Datapoint


@requires({'tc_original'})
@provides({'schema_items'})
class RankSchemaResd(PipelineStage):
    def __init__(self, conf: ExperimentConfig):
        super().__init__(conf)
        self.schema_repo = DatabaseSchemaRepo(conf.tables_path, conf.database_dir)

    async def _process_internal_single(self, d: Datapoint) -> StateUpdate:
        row = d.state
        schema_items = row.tc_original
        schema = self.schema_repo.dbs[d.input.db_id]
        refined_schema_items = []
        for item in schema_items:
            parts = item.split(".")
            table_name = parts[0]
            table_name = f"[{table_name}]"
            column_name = parts[1]
            column_name = f"[{column_name}]"
            if table_name not in schema.tables:
                raise Exception(f"Table {table_name} not found in schema")
            table = schema.tables[table_name]
            if column_name not in table and column_name != "[*]":
                raise Exception(f"Column {column_name} not found in table {table_name}")
            table_item = f"TABLE:{table_name}"
            if table_item not in refined_schema_items:
                refined_schema_items.append(f"TABLE:{table_name}")
            refined_schema_items.append(f"COLUMN:{table_name}.{column_name}")
        return {
            'schema_items': refined_schema_items
        }
