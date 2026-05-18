from src.conf.expr_conf_tpl import ExperimentConfig
from src.db.schema_repo import DatabaseSchemaRepo, DatabaseSchema
from src.pipeline.stage import PipelineStage, requires, provides, StateUpdate
from src.store.dp_repo import Datapoint, State


@requires({'padded_db_schema'})
@provides({'actual_to_symbol'})
class AddSymbolTable(PipelineStage):

    def __init__(self, conf: ExperimentConfig):
        super().__init__(conf)
        self.schema_repo = DatabaseSchemaRepo(conf.tables_path)

    def table_symbol(self, idx):
        return f"[T{idx}]"

    def col_symbol(self, idx):
        return f"[C{idx}]"

    async def _process_internal(self, d: Datapoint) -> StateUpdate:
        row = d.state
        schema = DatabaseSchema.from_yaml(row.padded_db_schema)
        tid = 1
        cid = 1
        symbol_to_actual = dict()
        actual_to_symbol = dict()
        for table_name, columns in schema.tables.items():
            table_symbol = self.table_symbol(tid)
            tid += 1
            symbol_to_actual[table_symbol] = table_name
            actual_to_symbol[table_name] = table_symbol
            table_star = f"{table_name}.[*]"
            table_symbol_star = f"{table_symbol}.[*]"
            symbol_to_actual[table_symbol_star] = table_star
            actual_to_symbol[table_star] = table_symbol_star
            for col_name in columns.keys():
                col_ref = f"{table_name}.{col_name}"
                col_symbol = f"{self.col_symbol(cid)}"
                cid += 1
                symbol_to_actual[col_symbol] = col_name
                actual_to_symbol[col_ref] = col_symbol
        updates = {
            # "symbol_to_actual": symbol_to_actual,
            "actual_to_symbol": actual_to_symbol
        }
        return updates
