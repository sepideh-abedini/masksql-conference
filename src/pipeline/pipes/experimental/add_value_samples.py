from src.conf.expr_conf_tpl import ExperimentConfig
from src.db.schema_repo import DatabaseSchema
from src.db.sqlite_facade import SqliteFacade
from src.pipeline.stage import StateUpdate, PipelineStage, provides, requires
from src.store.dp_repo import Datapoint


@requires({'db_schema'})
@provides({'db_schema_value_samples'})
class AddValueSamples(PipelineStage):

    def __init__(self, conf: ExperimentConfig):
        super().__init__(conf)
        self.dbf = SqliteFacade(conf.database_dir)

    async def _process_internal_single(self, d: Datapoint) -> StateUpdate:
        row = d.state
        db_id = d.input.db_id
        schema = DatabaseSchema.from_yaml(row.db_schema)
        schema_value_samples = self.add_value_samples(db_id, schema)
        return {
            "db_schema_value_samples": schema_value_samples.to_yaml()
        }

    def add_value_samples(self, db_id: str, schema: DatabaseSchema) -> DatabaseSchema:
        value_schema = DatabaseSchema()
        for t, cols in schema.tables.items():
            # tname = t.strip("[]")
            tname = t
            value_schema.tables[t] = dict()
            for c, col_data in cols.items():
                # cname = c.strip("[]")
                cname = c
                if isinstance(col_data, dict):
                    continue
                assert isinstance(col_data, str)
                col_type = col_data
                value_samples = self.dbf.get_values_in_column(db_id, tname, cname, 5)
                value_schema.tables[t][c] = {
                    "type": col_type,
                    "value_samples": ";".join(list(map(lambda v: str(v)[:15], value_samples)))
                }
        return value_schema
