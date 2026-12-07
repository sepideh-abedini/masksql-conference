import sys
from ctypes.wintypes import SHORT

from loguru import logger

from src.env import env


def configure_logging():
    try:
        logger.remove(0)
    except Exception:
        pass

    def stdout_filter(record):
        is_pipe = record["extra"].get("type") == "pipe"
        if is_pipe and not env.pipe_logs:
            return False

        is_prompt = record["extra"].get("type") == "prompt"
        if is_prompt and not env.prompt_logs:
            return False

        return True

    logger.add(
        sys.stderr,
        level=env.log_level,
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
