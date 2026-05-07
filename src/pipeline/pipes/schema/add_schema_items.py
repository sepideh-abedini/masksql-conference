from src.conf.expr_conf_tpl import ExperimentConfig
from src.db.schema_repo import DatabaseSchemaRepo
from src.pipeline.stage import PipelineStage
from src.store.dp_repo import Datapoint, State


class AddSchemaItems(PipelineStage):

    def __init__(self, conf: ExperimentConfig):
        super().__init__(conf)
        self.schema_repo = DatabaseSchemaRepo(conf.tables_path)

    async def _process_internal(self, d: Datapoint) -> State:
        row = d.input

        schema = self.schema_repo.dbs[row["db_id"]]

        schema_items = []

        for table, columns in schema.tables.items():
            schema_items.append(f"TABLE:{table}")

            for col, col_data in columns.items():
                schema_items.append(f"COLUMN:{table}.{col}")

            schema_items.append(f"COLUMN:{table}.[*]")

        state = d.state
        state["schema_items"] = schema_items

        return state
