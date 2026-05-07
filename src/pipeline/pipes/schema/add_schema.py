from src.conf.expr_conf_tpl import ExperimentConfig
from src.db.schema_repo import DatabaseSchemaRepo
from src.pipeline.stage import PipelineStage
from src.store.dp_repo import Datapoint, State


class AddSchema(PipelineStage):

    def __init__(self, conf: ExperimentConfig):
        super().__init__(conf, force=False)
        self.schema_repo = DatabaseSchemaRepo(conf.tables_path)

    async def _process_internal(self, d: Datapoint) -> State:
        input = d.input
        schema = self.schema_repo.dbs[input['db_id']]
        state = d.state
        state['schema'] = schema.to_yaml()
        return state
