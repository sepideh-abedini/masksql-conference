from src.conf.expr_conf_tpl import ExperimentConfig
from src.db.schema_repo import DatabaseSchemaRepo, DatabaseSchema
from src.pipeline.pipes.experimental.save_schema_links import SaveSchemaLinks
from src.pipeline.stage import StateUpdate, PipelineStage, provides, requires
from src.store.dp_repo import Datapoint
from src.utils.json_utils import read_json_to_dict


@provides(SaveSchemaLinks.save_props())
class CopyPreSchemaLinkData(PipelineStage):
    def __init__(self, conf: ExperimentConfig):
        super().__init__(conf)
        self.schema_links = read_json_to_dict(conf.schema_links, 'idx')

    async def _process_internal_single(self, d: Datapoint) -> StateUpdate:
        idx = d.input.idx
        if d.input.idx not in self.schema_links:
            raise RuntimeError(f"IDX = {d.input.idx} not found in schema_links.json")
        schema_links = self.schema_links[idx]
        updates = dict()
        for k in self.provides:
            updates[k] = schema_links[k]
        return updates
