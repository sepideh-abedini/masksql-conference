import os
import shutil
import subprocess
import sys
from pathlib import Path

from src.conf.expr_conf_tpl import ExperimentConfig
from src.pipeline.stage import PipelineStage, StateUpdate, provides
from src.store.dp_repo_new import Datapoint
from src.utils.json_utils import read_json, write_json

DEVICE = os.environ.get("RESD_DEVICE", "cpu")
RESD_SCRIPT = "src/resd/run_resd.sh"
WORK_DIR = Path("tmp/resd")
PYTHON_DIR = str(Path(sys.executable).parent)


@provides({'tc_original'})
class GenerateResd(PipelineStage):
    batch_size = sys.maxsize

    def __init__(self, conf: ExperimentConfig):
        super().__init__(conf)

    def prepare(self, dps: list[Datapoint]):
        shutil.rmtree(WORK_DIR, ignore_errors=True)
        WORK_DIR.mkdir(parents=True)
        ids = {d.input.idx for d in dps}
        questions = [q for q in read_json(self.conf.questions_path) if q["idx"] in ids]
        write_json(str(WORK_DIR / "questions.json"), questions)
        shutil.copy(self.conf.tables_path, WORK_DIR / "tables.json")
        databases = Path(self.conf.database_dir).resolve()
        (WORK_DIR / "databases").symlink_to(databases)

    async def _process_internal_batch(self, dps: list[Datapoint], batch_index: int) -> list[StateUpdate]:
        self.prepare(dps)
        env = {**os.environ, "PATH": PYTHON_DIR + os.pathsep + os.environ["PATH"]}
        subprocess.run(["bash", RESD_SCRIPT, str(WORK_DIR), DEVICE], env=env, check=True)
        rows = read_json(str(WORK_DIR / "resd_output.json"))
        ranks = {r["idx"]: r["tc_original"] for r in rows}
        return [{'tc_original': ranks[d.input.idx]} for d in dps]

    async def _process_internal_single(self, d: Datapoint) -> StateUpdate:
        return dict()
