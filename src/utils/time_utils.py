from datetime import datetime
from functools import wraps

from loguru import logger


class Timer:
    start_time: datetime

    def __init__(self):
        self.start_time = datetime.now()

    @staticmethod
    def start():
        return Timer()

    def lap(self) -> float:
        return (datetime.now() - self.start_time).total_seconds()


def timed(fn):
    @wraps(fn)
    async def wrapper(*args, **kwargs):
        timer = Timer.start()
        try:
            return await fn(*args, **kwargs)
        finally:
            elapsed = timer.lap()
            logger.info(f"{fn.__name__} took {elapsed:.2f}s")

    return wrapper


def timed_sync(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        timer = Timer.start()
        try:
            return fn(*args, **kwargs)
        finally:
            elapsed = timer.lap()
            logger.info(f"{fn.__name__} took {elapsed:.2f}s")

    return wrapper
