import shutil

from loguru import logger

from src.cli.command import Command
from src.env import env
from src.store.dp_repo_new import DatapointRepositoryNew

TMP_DIR = ".cache/tmp"


class Cleanup(Command):
    name = "cleanup"
    help = "Flush Redis datapoints and remove .cache/tmp/"

    def run(self):
        repo = DatapointRepositoryNew()
        repo.flush()
        logger.info(f"Flushed Redis db {env.datapoint_db}")
        shutil.rmtree(TMP_DIR, ignore_errors=True)
        logger.info(f"Removed {TMP_DIR}/")
