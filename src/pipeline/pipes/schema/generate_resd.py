import os
import shutil
import subprocess
import sys
from pathlib import Path

from loguru import logger

from src.conf.expr_conf_tpl import ExperimentConfig
from src.env import env
from src.pipeline.stage import PipelineStage, StateUpdate
from src.store.dp_repo_new import Datapoint
from src.utils.json_utils import read_json, write_json

RESD_SCRIPT = "src/resd/run_resd.sh"
WORK_DIR = Path(".cache/tmp/resd")
PYTHON_DIR = str(Path(sys.executable).parent)


class GenerateResd(PipelineStage):
    def __init__(self, conf: ExperimentConfig):
        super().__init__(conf)
        resd_path = Path(conf.resd_path)
        resd = read_json(str(resd_path)) if resd_path.exists() else []
        done = {r["idx"] for r in resd}
        ids = {d.input_idx for d in conf.dp_ids}
        questions = [q for q in read_json(conf.questions_path) if q["idx"] in ids - done]
        if not questions:
            logger.info("RESD output exists for all questions, skipping.")
            return
        logger.info(f"Running RESD on {len(questions)} questions.")
        self.run(questions)
        output = read_json(str(WORK_DIR / "resd_output.json"))
        write_json(str(resd_path), resd + output)

    def run(self, questions: list[dict]):
        shutil.rmtree(WORK_DIR, ignore_errors=True)
        WORK_DIR.mkdir(parents=True)
        write_json(str(WORK_DIR / "questions.json"), questions)
        shutil.copy(self.conf.tables_path, WORK_DIR / "tables.json")
        databases = Path(self.conf.database_dir).resolve()
        (WORK_DIR / "databases").symlink_to(databases)
        process_env = {**os.environ, "PATH": PYTHON_DIR + os.pathsep + os.environ["PATH"], "LOG_LEVEL": env.log_level}
        subprocess.run(["bash", RESD_SCRIPT, str(WORK_DIR), env.resd_device], env=process_env, check=True)

    async def _process_internal_single(self, d: Datapoint) -> StateUpdate:
        return dict()
