import os.path
import shutil
from typing import Dict, Any
from loguru import logger

from src.pipeline.stage import PipelineStage, requires
from src.store.dp_repo import Datapoint
from src.utils.json_utils import write_json, read_json


@requires({'schema_links', 'value_links'})
class SaveSchemaLinks(PipelineStage):
    def __init__(self, conf):
        super().__init__(conf)
        self.dp_save_path = os.path.join(".cache/tmp/schema_links")
        shutil.rmtree(self.dp_save_path, ignore_errors=True)
        os.makedirs(self.dp_save_path, exist_ok=True)

    @staticmethod
    def save_props():
        return {'values', 'value_links', 'schema_links', 'db_schema', 'schema_items'}

    def __del__(self):
        data = []
        for f in os.listdir(self.dp_save_path):
            if f.endswith(".json"):
                p = os.path.join(self.dp_save_path, f)
                obj = read_json(p)
                data.append(obj)
        logger.info(f"Saving {len(data)} datapoints to {self.conf.schema_links}")
        write_json(self.conf.schema_links, data)

    def single_dp_save_path(self, d: Datapoint):
        return os.path.join(self.dp_save_path, f"{d.input.idx}.json")

    async def _process_internal_single(self, d: Datapoint) -> Dict[str, Any]:
        obj = d.input.model_dump()
        for k in self.save_props():
            obj[k] = getattr(d.state, k)
        write_json(self.single_dp_save_path(d), obj)
        return dict()
