import argparse
import asyncio

from dotenv import load_dotenv

load_dotenv()
from src.expr.batch_expr_runner import PipeRunner

from src.utils.log_utils import configure_logging


async def main(conf_path):
    runner = PipeRunner(conf_path)
    await runner.run()


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument("-c", type=str, required=True)
    args = parser.parse_args()
    configure_logging()
    asyncio.run(main(args.c))
