import asyncio
import os
import sys
from argparse import Namespace

import redis
from loguru import logger

from src.cli.command import ConfigCommand
from src.cli.smoke_report import SmokeReport
from src.env import env
from src.store.dp_repo_new import REDIS_HOST, REDIS_PORT, DatapointRepositoryNew
from src.utils.json_utils import read_json
from src.utils.llm_util import send_prompt

RESD_MODEL = "local/resd/text2sql_schema_item_classifier/dense_classifier.pt"
TEST_PROMPT = "Reply with the single word OK."


class SmokeTest(ConfigCommand):
    name = "smoke"
    help = "Check services, files and model APIs"
    config_required = True

    def __init__(self, args: Namespace):
        super().__init__(args)
        self.conf = self.template().static
        self.report = SmokeReport()

    def check_env(self):
        if env.openai_api_key:
            self.report.add("env", True, "OPENAI_API_KEY is set")
        else:
            self.report.add("env", False, "OPENAI_API_KEY is missing in .env")

    def check_redis(self):
        address = f"{REDIS_HOST}:{REDIS_PORT}"
        try:
            repo = DatapointRepositoryNew()
            repo.r.ping()
            self.report.add("redis", True, f"Redis answers at {address}")
        except redis.RedisError as e:
            self.report.add("redis", False, f"Redis not reachable at {address}: {e}")

    def check_path(self, name: str, path: str):
        found = os.path.exists(path)
        kind = "folder" if os.path.isdir(path) else "file"
        state = "found" if found else "missing"
        self.report.add(name, found, f"{kind} {state}: {path}")

    def check_files(self):
        self.check_path("questions", self.conf.questions_path)
        self.check_path("tables", self.conf.tables_path)
        self.check_path("schema pool", self.conf.schema_options_path)
        self.check_path("domain labels", self.conf.all_tables_path)
        self.check_path("RESD model", RESD_MODEL)

    def check_databases(self):
        questions = read_json(self.conf.questions_path)
        db_ids = sorted({q["db_id"] for q in questions})
        missing = []
        for db_id in db_ids:
            path = os.path.join(self.conf.database_dir, db_id, f"{db_id}.sqlite")
            if not os.path.exists(path):
                missing.append(db_id)
        if missing:
            self.report.add("databases", False, f"SQLite file missing for: {missing}")
        else:
            self.report.add("databases", True, f"SQLite file found for all {len(db_ids)} databases")

    async def check_model(self, model: str):
        name = f"model {model}"
        try:
            answer, _ = await send_prompt(TEST_PROMPT, model=model)
            self.report.add(name, bool(answer), "answered a test prompt")
        except Exception as e:
            self.report.add(name, False, f"failed a test prompt: {str(e)[:100]}")

    async def check_models(self):
        models = self.conf.models
        names = sorted({models.linking, models.schema_linking, models.sql_gen, models.repair, models.attack})
        checks = [self.check_model(name) for name in names]
        await asyncio.gather(*checks)

    def run(self):
        logger.info(f"Smoke test for {self.config}")
        self.check_env()
        self.check_redis()
        self.check_files()
        self.check_databases()
        asyncio.run(self.check_models())
        self.report.show()
        if self.report.failed:
            sys.exit(1)
