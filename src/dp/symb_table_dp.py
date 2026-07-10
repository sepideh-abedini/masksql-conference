from loguru import logger

from src.pipe.processor.list_transformer import JsonListTransformer
from src.pipe.processor.mask_options import MaskParams
from src.pipe.schema_repo import DatabaseSchemaRepo, DatabaseSchema
from src.preempt.dp_tem_encryptor import DpTemEncryptor


class AddSymbolTableDp(JsonListTransformer):
    params: MaskParams

    def __init__(self, tables_path, params: MaskParams):
        super().__init__(False)
        self.params = params
        self.schema_repo = DatabaseSchemaRepo(tables_path)
        self.encryptor = DpTemEncryptor(params)

    def get_per_word_epsilon(self, row):
        filtered_schema_links = row['filtered_schema_links']
        filtered_value_links = row['filtered_value_links']
        all_terms = set(filtered_schema_links.keys()).union(set(filtered_value_links.keys()))
        num_words = len(all_terms)
        total_epsilon = self.params.epsilon
        per_word_epsilon = total_epsilon / num_words
        return per_word_epsilon

    def get_table_symbol(self, table_name, row):
        per_word_epsilon = self.get_per_word_epsilon(row)
        table_name_strip = table_name[1:-1]
        try:
            table_symbol = self.encryptor.encrypt_table(per_word_epsilon, table_name_strip)
        except Exception as e:
            logger.error(f"Failed to encrypt table {table_name}")
            raise e
        return f"{table_symbol}"

    def get_col_symbol(self, column_name, row):
        per_word_epsilon = self.get_per_word_epsilon(row)
        col_name_strip = column_name[1:-1]
        try:
            col_symbol = self.encryptor.encrypt_column(per_word_epsilon, col_name_strip)
        except Exception as e:
            logger.error(f"Failed to encrypt col {column_name}")
            raise e
        return f"{col_symbol}"

    async def _process_row(self, row):
        schema = DatabaseSchema.from_yaml(row['schema'])
        symbol_table = dict()
        rev_table = dict()
        for table_name, columns in schema.tables.items():
            table_symbol = self.get_table_symbol(table_name, row)
            symbol_table[table_symbol] = table_name
            rev_table[table_name] = table_symbol
            table_star = f"{table_name}.[*]"
            table_symbol_star = f"{table_symbol}.[*]"
            symbol_table[table_symbol_star] = table_star
            rev_table[table_star] = table_symbol_star
            for col_name in columns.keys():
                col_ref = f"{table_name}.{col_name}"
                col_symbol = self.get_col_symbol(col_name, row)
                symbol_table[col_symbol] = col_ref
                rev_table[col_ref] = col_symbol
        row['symbolic'] = {
            "to_name": symbol_table,
            "to_symbol": rev_table
        }
        logger.info(f"Encrypted schema for {row['idx']}")
        return row
