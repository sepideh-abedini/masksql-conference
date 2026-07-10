from loguru import logger
from src.conf.expr_conf_tpl import ExperimentConfig
from src.db.schema_repo import DatabaseSchemaRepo, DatabaseSchema
from src.old.preempt.dp_encryptor import DpEncryptor
from src.old.preempt.hash_encryptor import HashEncryptor
from src.old.preempt.mask_options import MaskParams
from src.old.preempt.merged_fpe_encryptor import MergedPreemptEncryptor
from src.old.preempt.sep_fpe_encryptor import PreemptEncryptor
from src.pipeline.stage import PipelineStage
from src.store.dp_repo import Datapoint

# from src.pipe.processor.mask_options import MaskParams
# from src.preempt.dp_encryptor import DpEncryptor
# from src.preempt.hash_encryptor import HashEncryptor
# from src.preempt.preempt import PreemptEncryptor
# from src.preempt.preempt_merged_domain import MergedPreemptEncryptor

class AddSymbolTablePreempt(PipelineStage):
    params: MaskParams

    def __init__(self, conf: ExperimentConfig, tables_path, encryption, params: MaskParams):
        super().__init__(conf)
        self.params = params
        self.schema_repo = DatabaseSchemaRepo(tables_path)
        if encryption == "fpe-sep":
            self.encryptor = PreemptEncryptor()
        elif encryption == "fpe-merged":
            self.encryptor = MergedPreemptEncryptor()
        elif encryption == "dp":
            self.encryptor = DpEncryptor(params)
        elif encryption == "hash":
            self.encryptor = HashEncryptor(params)
        else:
            # raise RuntimeError(f"Unknown encryption type {encryption}")
            self.encryptor = None

    def get_table_symbol(self, table_name):
        table_name_strip = table_name[1:-1]
        try:
            table_symbol = self.encryptor.encrypt_table(table_name_strip)
        except Exception as e:
            logger.error(f"Failed to encrypt table {table_name}")
            raise e
        return f"{table_symbol}"

    def get_col_symbol(self, column_name):
        col_name_strip = column_name[1:-1]
        try:
            col_symbol = self.encryptor.encrypt_column(col_name_strip)
        except Exception as e:
            logger.error(f"Failed to encrypt col {column_name}")
            raise e
        return f"{col_symbol}"

    def get_all_linked_terms(self, row):
        value_links = row['value_links']
        schema_links = row['schema_links']
        all_terms = set(value_links.keys()).union(set(schema_links.keys()))
        return all_terms

    async def _process_row(self, row):
        if isinstance(self.encryptor, DpEncryptor):
            all_terms = self.get_all_linked_terms(row)
            self.encryptor.set_per_word_epsilon(self.params.epsilon, len(all_terms))
        schema = DatabaseSchema.from_yaml(row['schema'])
        symbol_table = dict()
        rev_table = dict()
        for table_name, columns in schema.tables.items():
            table_symbol = self.get_table_symbol(table_name)
            symbol_table[table_symbol] = table_name
            rev_table[table_name] = table_symbol
            table_star = f"{table_name}.[*]"
            table_symbol_star = f"{table_symbol}.[*]"
            symbol_table[table_symbol_star] = table_star
            rev_table[table_star] = table_symbol_star
            for col_name in columns.keys():
                col_ref = f"{table_name}.{col_name}"
                col_symbol = self.get_col_symbol(col_name)
                symbol_table[col_symbol] = col_ref
                rev_table[col_ref] = col_symbol
        row['symbolic'] = {
            "to_name": symbol_table,
            "to_symbol": rev_table
        }
        return row


