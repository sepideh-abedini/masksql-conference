import os
import sys
from ctypes.wintypes import SHORT

from loguru import logger

LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
SHOW_PIPE_LOGS = bool(int(os.getenv("PIPE_LOGS", 0)))
SHOW_PROMPT_LOGS = bool(int(os.getenv("PROMPT_LOGS", 0)))


def configure_logging():
    try:
        logger.remove(0)
    except Exception:
        pass

    def stdout_filter(record):
        is_pipe = record["extra"].get("type") == "pipe"
        if is_pipe and not SHOW_PIPE_LOGS:
            return False

        is_prompt = record["extra"].get("type") == "prompt"
        if is_prompt and not SHOW_PROMPT_LOGS:
            return False

        return True

    logger.add(
        sys.stderr,
        level=LOG_LEVEL,
        colorize=True,
        enqueue=True,
        filter=stdout_filter,
        format="<green>{time:HH:mm:ss}[{process.id}] | </green><level>{level}: {message}</level>"
    )

    # logger.add(sys.stderr, level=LOG_LEVEL, colorize=True, enqueue=True,
    #            filter=lambda record: record["extra"].get("type") != "pipe",
    #            format="<green>{time:HH:mm:ss}[{process.id}] | </green><level> {level}: {message}</level>")
    #
    # logger.add(
    #     "logs/prompts.log",
    #     level="DEBUG",
    #     enqueue=True,
    #     filter=lambda record: record["extra"].get("type") == "prompt",
    #     format="{message}",
    # )
