from src.conf.expr_conf_tpl import ExperimentConfig
from src.db.schema_repo import DatabaseSchema, DatabaseSchemaRepo
from src.enc.encryptor import Encryptor
from src.enc.mask_encryptor import MaskEncryptor
from src.pipeline.stage import PipelineStage, StateUpdate, provides, requires
from src.store.dp_repo_new import Datapoint


@requires({"db_schema"})
@provides({"actual_to_symbol"})
class AddSymbolTable(PipelineStage):
    def __init__(self, conf: ExperimentConfig):
        super().__init__(conf)
        self.schema_repo = DatabaseSchemaRepo(conf.tables_path, conf.database_dir)

    def _get_encryptor(self, d: Datapoint) -> Encryptor:
        return MaskEncryptor()

    async def _process_internal_single(self, d: Datapoint) -> StateUpdate:
        row = d.state
        db_schema = row.db_schema
        assert db_schema is not None
        schema = DatabaseSchema.from_yaml(db_schema)
        encryptor = self._get_encryptor(d)
        symbol_to_actual = {}
        actual_to_symbol = {}
        for table_name, columns in schema.tables.items():
            table_symbol = encryptor.encrypt_table(table_name)
            symbol_to_actual[table_symbol] = table_name
            actual_to_symbol[table_name] = table_symbol
            table_star = f"{table_name}.[*]"
            table_symbol_star = f"{table_symbol}.[*]"
            symbol_to_actual[table_symbol_star] = table_star
            actual_to_symbol[table_star] = table_symbol_star
            for col_name in columns:
                col_ref = f"{table_name}.{col_name}"
                col_symbol = encryptor.encrypt_column(col_name)
                symbol_to_actual[col_symbol] = col_name
                actual_to_symbol[col_ref] = col_symbol
        return {
            "actual_to_symbol": actual_to_symbol
        }
