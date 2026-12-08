import random

from src.conf.expr_conf_tpl import ExperimentConfig
from src.db.schema_repo import DatabaseSchemaRepo, DatabaseSchema
from src.pipeline.stage import PipelineStage, provides, requires, StateUpdate
from src.store.dp_repo_new import Datapoint


@requires({'db_schema'})
@provides({'actual_to_symbol'})
class AddSymbolTableRand(PipelineStage):

    def __init__(self, conf: ExperimentConfig):
        super().__init__(conf)
        self.schema_repo = DatabaseSchemaRepo(conf.tables_path, conf.database_dir)
        self.col_ids = list(range(10, 501))
        random.shuffle(self.col_ids)
        self.table_ids = list(range(20, 100))
        random.shuffle(self.table_ids)

    def table_symbol(self, idx):
        return f"[T{idx}]"

    def col_symbol(self, idx):
        return f"[C{idx}]"

    async def _process_internal_single(self, d: Datapoint) -> StateUpdate:
        row = d.state
        schema = DatabaseSchema.from_yaml(row.db_schema)
        tid = 0
        cid = 0
        symbol_to_actual = dict()
        actual_to_symbol = dict()
        for table_name, columns in schema.tables.items():
            table_id = self.table_ids[tid]
            table_symbol = self.table_symbol(table_id)
            tid += 1
            symbol_to_actual[table_symbol] = table_name
            actual_to_symbol[table_name] = table_symbol
            table_star = f"{table_name}.[*]"
            table_symbol_star = f"{table_symbol}.[*]"
            symbol_to_actual[table_symbol_star] = table_star
            actual_to_symbol[table_star] = table_symbol_star
            for col_name in columns.keys():
                col_ref = f"{table_name}.{col_name}"
                col_id = self.col_ids[cid]
                col_symbol = f"{self.col_symbol(col_id)}"
                cid += 1
                symbol_to_actual[col_symbol] = col_name
                actual_to_symbol[col_ref] = col_symbol

        updates = {
            "actual_to_symbol": actual_to_symbol
        }
        return updates
