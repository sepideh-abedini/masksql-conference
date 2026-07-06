from src.conf.expr_conf_tpl import ExperimentConfig
from src.db.schema_repo import DatabaseSchemaRepo, DatabaseSchema
from src.enc.encryptor_factory import EncryptorFactory
from src.pipeline.stage import PipelineStage, requires, provides, StateUpdate
from src.store.dp_repo import Datapoint, State


@requires({'db_schema'})
@provides({'actual_to_symbol'})
class AddSymbolTable(PipelineStage):

    def __init__(self, conf: ExperimentConfig):
        super().__init__(conf)
        self.schema_repo = DatabaseSchemaRepo(conf.tables_path, conf.database_dir)
        self.enc_factory = EncryptorFactory(conf)

    def table_symbol(self, idx):
        return f"[T{idx}]"

    def col_symbol(self, idx):
        return f"[C{idx}]"

    async def _process_internal_single(self, d: Datapoint) -> StateUpdate:
        row = d.state
        schema = DatabaseSchema.from_yaml(row.db_schema)
        encryptor = self.enc_factory.create()
        symbol_to_actual = dict()
        actual_to_symbol = dict()
        for table_name, columns in schema.tables.items():
            table_symbol = encryptor.encrypt_table(table_name)
            symbol_to_actual[table_symbol] = table_name
            actual_to_symbol[table_name] = table_symbol
            table_star = f"{table_name}.[*]"
            table_symbol_star = f"{table_symbol}.[*]"
            symbol_to_actual[table_symbol_star] = table_star
            actual_to_symbol[table_star] = table_symbol_star
            for col_name in columns.keys():
                col_ref = f"{table_name}.{col_name}"
                col_symbol = encryptor.encrypt_column(col_name)
                symbol_to_actual[col_symbol] = col_name
                actual_to_symbol[col_ref] = col_symbol
        updates = {
            # "symbol_to_actual": symbol_to_actual,
            "actual_to_symbol": actual_to_symbol
        }
        return updates
