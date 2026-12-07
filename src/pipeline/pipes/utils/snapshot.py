import os
import shutil
import sys

from loguru import logger

from src.conf.expr_conf_tpl import ExperimentConfig
from src.pipeline.pipes.utils.readonly_stage import ReadonlyStage
from src.pipeline.stage import StateUpdate
from src.store.dp_repo import Datapoint
from src.utils.json_utils import read_json, write_json

EXPORTS_DIR = os.environ.get("EXPORTS_DIR", "exports")


class Snapshot(ReadonlyStage):
    batch_size = sys.maxsize

    def __init__(self, conf: ExperimentConfig):
        super().__init__(conf)
        self.snapshot_dir = os.path.join("tmp", str(conf.idx), "snapshots")
        shutil.rmtree(self.snapshot_dir, ignore_errors=True)
        os.makedirs(self.snapshot_dir)

    async def read(self, d: Datapoint):
        path = os.path.join(self.snapshot_dir, f"{d.idx.input_idx}.json")
        write_json(path, d.model_dump(mode="json"))

    async def _process_internal_batch(self, dps: list[Datapoint], batch_index: int) -> list[StateUpdate]:
        updates = await super()._process_internal_batch(dps, batch_index)
        self.export()
        return updates

    def export(self):
        data = []
        for f in sorted(os.listdir(self.snapshot_dir)):
            if f.endswith(".json"):
                data.append(read_json(os.path.join(self.snapshot_dir, f)))
        export_dir = os.path.join(EXPORTS_DIR, self.conf.idx.template_idx)
        os.makedirs(export_dir, exist_ok=True)
        export_path = os.path.join(export_dir, f"{self.conf.idx}.json")
        logger.info(f"Saving {len(data)} datapoints to {export_path}")
        write_json(export_path, data)
        write_json(os.path.join(export_dir, f"{self.conf.idx}.conf.json"), self.conf.model_dump(mode="json"))
