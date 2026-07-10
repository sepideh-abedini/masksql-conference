from typing import Dict, Any

from loguru import logger

from src.conf.expr_conf_tpl import ExperimentConfig
from src.db.schema_repo import DatabaseSchemaRepo, DatabaseSchema
from src.dp.dp_tem_encryptor import DpTemEncryptor
from src.pipeline.stage import requires, provides, PipelineStage, StateUpdate
from src.store.dp_repo_new import Datapoint


@requires({'db_schema'})
@provides({'actual_to_symbol'})
class AddSymbolTableDp(PipelineStage):
    def __init__(self, conf: ExperimentConfig):
        super().__init__(conf)
        self.schema_repo = DatabaseSchemaRepo(conf.tables_path, conf.database_dir)
        self.encryptor = DpTemEncryptor(conf)

    def get_per_word_epsilon(self, dp: Datapoint):
        filtered_schema_links = dp.state.schema_links
        filtered_value_links = dp.state.value_links
        all_terms = set(filtered_schema_links.keys()).union(set(filtered_value_links.keys()))
        num_words = len(all_terms)
        total_epsilon = self.conf.epsilon
        per_word_epsilon = total_epsilon / num_words
        return per_word_epsilon

    def get_table_symbol(self, table_name, d: Datapoint):
        per_word_epsilon = self.get_per_word_epsilon(d)
        table_name_strip = table_name[1:-1]
        try:
            table_symbol = self.encryptor.encrypt_table(per_word_epsilon, table_name_strip)
        except Exception as e:
            logger.error(f"Failed to encrypt table {table_name}")
            raise e
        return f"{table_symbol}"

    def get_col_symbol(self, column_name, d: Datapoint):
        per_word_epsilon = self.get_per_word_epsilon(d)
        col_name_strip = column_name[1:-1]
        try:
            col_symbol = self.encryptor.encrypt_column(per_word_epsilon, col_name_strip)
        except Exception as e:
            logger.error(f"Failed to encrypt col {column_name}")
            raise e
        return f"{col_symbol}"

    async def _process_internal_single(self, d: Datapoint) -> StateUpdate:
        schema = DatabaseSchema.from_yaml(d.state.db_schema)
        symbol_to_actual = dict()
        actual_to_symbol = dict()
        for table_name, columns in schema.tables.items():
            table_symbol = self.get_table_symbol(table_name, d.state.db_schema)
            symbol_to_actual[table_symbol] = table_name
            actual_to_symbol[table_name] = table_symbol
            table_star = f"{table_name}.[*]"
            table_symbol_star = f"{table_symbol}.[*]"
            symbol_to_actual[table_symbol_star] = table_star
            actual_to_symbol[table_star] = table_symbol_star
            for col_name in columns.keys():
                col_ref = f"{table_name}.{col_name}"
                col_symbol = self.get_col_symbol(col_name, d.state.db_schema)
                symbol_to_actual[col_symbol] = col_ref
                actual_to_symbol[col_ref] = col_symbol

        updates = {"actual_to_symbol": actual_to_symbol}
        return updates
