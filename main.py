import argparse
import asyncio

from dotenv import load_dotenv

load_dotenv()

from src.expr.expr_runner import ExperimentRunner

from src.utils.log_utils import configure_logging


async def main(conf_path):
    runner = ExperimentRunner(conf_path)
    await runner.run()
    # await runner.report()


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument("-c", type=str, required=True)
    args = parser.parse_args()
    configure_logging()
    asyncio.run(main(args.c))
