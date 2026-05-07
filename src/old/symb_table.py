from src.conf.expr_conf_tpl import ExperimentConfig
from src.db.schema_repo import DatabaseSchemaRepo, DatabaseSchema
from src.pipeline.stage import PipelineStage
from src.store.dp_repo import Datapoint, State


class AddSymbolTable(PipelineStage):

    def __init__(self, conf: ExperimentConfig):
        super().__init__(conf, force=True)
        self.schema_repo = DatabaseSchemaRepo(conf.tables_path)

    def table_symbol(self, idx):
        return f"[T{idx}]"

    def col_symbol(self, idx):
        return f"[C{idx}]"

    async def _process_internal(self, d: Datapoint) -> State:
        row = d.state
        schema = DatabaseSchema.from_yaml(row['schema'])
        tid = 1
        cid = 1
        symbol_table = dict()
        rev_table = dict()
        for table_name, columns in schema.tables.items():
            table_symbol = self.table_symbol(tid)
            tid += 1
            symbol_table[table_symbol] = table_name
            rev_table[table_name] = table_symbol
            table_star = f"{table_name}.[*]"
            table_symbol_star = f"{table_symbol}.[*]"
            symbol_table[table_symbol_star] = table_star
            rev_table[table_star] = table_symbol_star
            for col_name in columns.keys():
                col_ref = f"{table_name}.{col_name}"
                col_symbol = f"{self.col_symbol(cid)}"
                cid += 1
                symbol_table[col_symbol] = col_name
                rev_table[col_ref] = col_symbol
        row['symbolic'] = {
            "to_name": symbol_table,
            "to_symbol": rev_table
        }
        return row
