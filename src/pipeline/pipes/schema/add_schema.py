from src.conf.expr_conf_tpl import ExperimentConfig
from src.db.schema_repo import DatabaseSchemaRepo
from src.pipeline.stage import PipelineStage
from src.store.dp_repo import Datapoint


class AddSchema(PipelineStage):

    def __init__(self, conf: ExperimentConfig):
        super().__init__(conf)
        self.schema_repo = DatabaseSchemaRepo(conf.tables_path)

    async def process(self, d: Datapoint) -> Datapoint:
        row = d.input
        schema = self.schema_repo.dbs[row['db_id']]
        d.state['full_schema'] = schema.to_yaml()
        return row
