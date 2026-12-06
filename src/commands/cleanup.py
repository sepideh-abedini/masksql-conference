import os
import shutil

from loguru import logger

from src.commands.command import Command
from src.commands.env import Env

TMP_DIR = "tmp"


class Cleanup(Command):
    def run(self):
        client = Env.redis()
        client.flushdb()
        logger.info(f"Flushed Redis db {os.environ['DATAPOINT_DB']}")
        shutil.rmtree(TMP_DIR, ignore_errors=True)
        logger.info(f"Removed {TMP_DIR}/")
