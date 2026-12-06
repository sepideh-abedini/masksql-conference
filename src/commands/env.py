import os

import redis
from dotenv import load_dotenv

REDIS_HOST = "localhost"
REDIS_PORT = 6379


class Env:
    @staticmethod
    def load(limit: int | None, start: int | None, force: bool):
        if limit is not None:
            os.environ["LIMIT"] = str(limit)
        if start is not None:
            os.environ["START"] = str(start)
        if force:
            os.environ["OVERRIDE_STAGE"] = "0"
        load_dotenv()

    @staticmethod
    def redis() -> redis.Redis:
        db = int(os.environ["DATAPOINT_DB"])
        return redis.Redis(host=REDIS_HOST, port=REDIS_PORT, db=db)
