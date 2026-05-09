from src.conf.expr_conf_tpl import ExperimentConfig
from src.db.schema_repo import DatabaseSchemaRepo
from src.pipeline.stage import PipelineStage, provides, StateUpdate
from src.store.dp_repo import Datapoint, State


@provides({'schema'})
class AddSchema(PipelineStage):

    def __init__(self, conf: ExperimentConfig):
        super().__init__(conf)
        self.schema_repo = DatabaseSchemaRepo(conf.tables_path)

    async def _process_internal(self, d: Datapoint) -> StateUpdate:
        input = d.input
        schema = self.schema_repo.dbs[input.db_id]
        return {'schema': schema.to_yaml()}
