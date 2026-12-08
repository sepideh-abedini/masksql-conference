from typing import Dict, Union, Any

from src.conf.expr_conf_tpl import ExperimentConfig
from src.db.schema_repo import DatabaseSchemaRepo, DatabaseSchema
from src.pipeline.stage import PipelineStage, requires, provides, StateUpdate
from src.store.dp_repo_new import Datapoint
from src.store.state import State
from loguru import logger


@requires({'db_schema', 'actual_to_symbol'})
@provides({'symbolic_schema', 'symbol_to_actual'})
class AddSymbolicSchemaWorkshop(PipelineStage):

    def __init__(self, conf: ExperimentConfig, prop_name="schema"):
        super().__init__(conf)
        self.schema_repo = DatabaseSchemaRepo(conf.tables_path, conf.database_dir)
        self.prop_name = prop_name

    def get_col_symbol(
            self, table_name: str, col_name: str, symbol_table: dict[str, str]
    ) -> str:
        col_ref = f"{table_name}.{col_name}"
        return symbol_table[col_ref]

    def get_table_symbol(self, table_name: str, symbol_table: dict[str, str]) -> str:
        return symbol_table[table_name]

    def get_symbolic_col_data(
            self, col_data: str | dict[str, Any], symbol_table: dict[str, str]
    ) -> str | dict[str, Any]:
        symbolic_col_data: str | dict[str, Any]
        if isinstance(col_data, dict) and "foreign_key" in col_data:
            symbolic_col_data = col_data.copy()
            foreign_col_ref = symbolic_col_data["foreign_key"]
            table_name = foreign_col_ref.split(".")[0]
            if table_name not in symbol_table or foreign_col_ref not in symbol_table:
                logger.warning(f"Invalid FK {foreign_col_ref}: table {table_name} not found in symbol table, removing fk relationship!")
                return col_data['type']
            table_symbol = self.get_table_symbol(table_name, symbol_table)
            column_name = foreign_col_ref.split(".")[1]
            column_symbol = self.get_col_symbol(table_name, column_name, symbol_table)
            symbolic_col_data["foreign_key"] = f"{table_symbol}.{column_symbol}"
        else:
            symbolic_col_data = col_data
        return symbolic_col_data

    def get_symb_schema(
            self, schema: DatabaseSchema, symbol_table: dict[str, str]
    ) -> DatabaseSchema:
        symbolic_schema = DatabaseSchema()

        for table_name, columns in list(schema.tables.items()):
            symbolic_columns = {}
            for col_name, col_data in columns.items():
                col_symbol = self.get_col_symbol(table_name, col_name, symbol_table)
                symbolic_col_data = self.get_symbolic_col_data(col_data, symbol_table)
                symbolic_columns[col_symbol] = symbolic_col_data
            table_symbol = self.get_table_symbol(table_name, symbol_table)
            symbolic_schema.tables[table_symbol] = symbolic_columns
        return symbolic_schema

    def get_reverse_dict(
            self, schema: DatabaseSchema, symbol_table: dict[str, str]
    ) -> dict[str, str]:
        reverse_dict = {}
        for table_name, columns in list(schema.tables.items()):
            table_symbol = symbol_table[table_name]
            reverse_dict[table_symbol] = table_name
            for col_name, _col_data in columns.items():
                col_ref = f"{table_name}.{col_name}"
                col_symbol = symbol_table[col_ref]
                reverse_dict[f"{table_symbol}.{col_symbol}"] = col_ref
                reverse_dict[col_symbol] = col_ref
        return reverse_dict

    async def _process_internal_single(self, d: Datapoint) -> StateUpdate:
        row = d.state
        schema = DatabaseSchema.from_yaml(row.db_schema)
        actual_to_symbol = row.actual_to_symbol

        symbolic_schema = self.get_symb_schema(schema, actual_to_symbol)

        reverse_dict = self.get_reverse_dict(schema, actual_to_symbol)
        updates = {
            'symbolic_schema': symbolic_schema.to_yaml(),
            'symbol_to_actual': reverse_dict,
        }
        return updates
