from src.conf.expr_conf_tpl import ExperimentConfig
from src.db.schema_repo import DatabaseSchemaRepo, DatabaseSchema
from src.pipeline.stage import StateUpdate, PipelineStage, provides, requires
from src.store.dp_repo import Datapoint
from src.utils.json_utils import read_json_to_dict


@provides({'schema_links', 'values', 'value_links'})
class CopySchemaLinksFromGold(PipelineStage):
    def __init__(self, conf: ExperimentConfig):
        super().__init__(conf)

    async def _process_internal_single(self, d: Datapoint) -> StateUpdate:
        value_links = d.input.gold_value_links
        return {
            'values': value_links.keys(),
            'value_links': value_links,
            'schema_links': d.input.gold_schema_links
        }
