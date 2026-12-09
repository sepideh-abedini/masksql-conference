import platform
import subprocess
import sys
from datetime import datetime

from loguru import logger

from src.env import env

LOGS_DIR = ".cache/logs"
FILE_FORMAT = "{time:HH:mm:ss}[{process.id}] | {level}: {message}"
SECRETS = {"openai_api_key", "hf_token"}


def is_prompt(record) -> bool:
    return record["extra"].get("type") == "prompt"


def is_app(record) -> bool:
    return not is_prompt(record)


def configure_logging():
    try:
        logger.remove(0)
    except Exception:
        pass

    def stdout_filter(record):
        is_pipe = record["extra"].get("type") == "pipe"
        if is_pipe and not env.pipe_logs:
            return False

        return is_app(record)

    logger.add(
        sys.stderr,
        level=env.log_level,
        colorize=True,
        enqueue=True,
        filter=stdout_filter,
        format="<green>{time:HH:mm:ss}[{process.id}] | </green><level>{level}: {message}</level>"
    )

    stamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")

    logger.add(
        f"{LOGS_DIR}/app-{stamp}.log",
        level="DEBUG",
        enqueue=True,
        filter=is_app,
        format=FILE_FORMAT
    )

    logger.add(
        f"{LOGS_DIR}/prompts-{stamp}.log",
        level="DEBUG",
        enqueue=True,
        filter=is_prompt,
        format=FILE_FORMAT
    )



def log_run_info():
    settings = env.model_dump(exclude=SECRETS)
    logger.debug(f"Command: {' '.join(sys.argv)}")
    logger.debug(f"Python: {sys.version}")
    logger.debug(f"Platform: {platform.platform()}")
    logger.debug(f"Env: {settings}")
