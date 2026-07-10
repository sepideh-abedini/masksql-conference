import os

from src.conf.expr_conf_tpl import ExperimentConfig
from src.pipeline.pipes.utils.readonly_stage import ReadonlyStage
from src.pipeline.stage import PipelineStage
from src.store.dp_repo import Datapoint
from src.utils.json_utils import write_json


class Snapshot(ReadonlyStage):
    out_dir = "tmp/snapshots"

    async def read(self, d: Datapoint):
        expr_stage_dir = os.path.join(self.out_dir, str(self.conf.idx), f"stage-{d.stage}")
        os.makedirs(expr_stage_dir, exist_ok=True)
        snapshot_file = os.path.join(expr_stage_dir, f"{d.idx.input_idx}.json")
        write_json(snapshot_file, d.model_dump())
