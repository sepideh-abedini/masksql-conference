from src.conf.expr_conf_tpl import ExperimentConfig
from src.db.schema_repo import DatabaseSchemaRepo
from src.pipeline.stage import PipelineStage, provides, StateUpdate
from src.store.dp_repo_new import Datapoint
from src.store.state import State


@provides({'db_schema'})
class AddSchema(PipelineStage):

    def __init__(self, conf: ExperimentConfig):
        super().__init__(conf)
        self.schema_repo = DatabaseSchemaRepo(conf.tables_path, conf.database_dir)

    async def _process_internal_single(self, d: Datapoint) -> StateUpdate:
        schema = self.schema_repo.dbs[d.input.db_id]
        return {'db_schema': schema.to_yaml()}
