from src.conf.expr_conf_tpl import ExperimentConfig
from src.db.schema_repo import DatabaseSchemaRepo, DatabaseSchema
from src.pipeline.stage import StateUpdate, PipelineStage, provides, requires
from src.store.dp_repo import Datapoint
from src.utils.json_utils import read_json_to_dict


@provides({'schema_links', 'values', 'value_links'})
class CopySchemaLinks(PipelineStage):
    def __init__(self, conf: ExperimentConfig):
        super().__init__(conf)
        self.schema_links = read_json_to_dict(conf.schema_links, 'idx')

    async def _process_internal_single(self, d: Datapoint) -> StateUpdate:
        idx = d.input.idx
        if d.input.idx not in self.schema_links:
            raise RuntimeError(f"IDX = {d.input.idx} not found in schema_links.json")
        schema_links = self.schema_links[idx]
        return {
            'values': schema_links['values'],
            'value_links': schema_links['value_links'],
            'schema_links': schema_links['schema_links']
        }
