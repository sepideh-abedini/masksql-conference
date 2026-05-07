import random

from src.conf.expr_conf_tpl import ExperimentConfig
from src.db.schema_repo import DatabaseSchemaRepo, DatabaseSchema
from src.pipeline.stage import PipelineStage
from src.store.dp_repo import Datapoint


class AddSymbolTableRand(PipelineStage):

    def __init__(self, conf: ExperimentConfig, tables_path: str):
        super().__init__(conf, force=True)
        self.schema_repo = DatabaseSchemaRepo(tables_path)
        self.col_ids = list(range(10, 501))
        random.shuffle(self.col_ids)
        self.table_ids = list(range(20, 100))
        random.shuffle(self.table_ids)

    def table_symbol(self, idx):
        return f"[T{idx}]"

    def col_symbol(self, idx):
        return f"[C{idx}]"

    async def _process_internal(self, d: Datapoint) -> Datapoint:
        row = d.state
        schema = DatabaseSchema.from_yaml(row['schema'])
        tid = 0
        cid = 0
        symbol_table = dict()
        rev_table = dict()
        for table_name, columns in schema.tables.items():
            table_id = self.table_ids[tid]
            table_symbol = self.table_symbol(table_id)
            tid += 1
            symbol_table[table_symbol] = table_name
            rev_table[table_name] = table_symbol
            table_star = f"{table_name}.[*]"
            table_symbol_star = f"{table_symbol}.[*]"
            symbol_table[table_symbol_star] = table_star
            rev_table[table_star] = table_symbol_star
            for col_name in columns.keys():
                col_ref = f"{table_name}.{col_name}"
                col_id = self.col_ids[cid]
                col_symbol = f"{self.col_symbol(col_id)}"
                cid += 1
                symbol_table[col_symbol] = col_name
                rev_table[col_ref] = col_symbol
        row['symbolic'] = {
            "to_name": symbol_table,
            "to_symbol": rev_table
        }
        return d


class AddValueSymbolTable(PipelineStage):

    def __init__(self, conf: ExperimentConfig, tables_path: str):
        super().__init__(conf, force=True)
        self.schema_repo = DatabaseSchemaRepo(tables_path)

    async def _process_internal(self, d: Datapoint) -> Datapoint:
        row = d.state
        vid = 1
        value_links = row['value_links']
        symbol_table = row['symbolic']['to_symbol']
        to_value = dict()
        for value in value_links.keys():
            symbol = f"[V{vid}]"
            symbol_table[value] = symbol
            to_value[symbol] = value
            vid += 1
        row['symbolic']['to_symbol'] = symbol_table
        row['symbolic']['to_value'] = to_value
        return d
