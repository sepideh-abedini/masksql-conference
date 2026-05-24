import asyncio

from dotenv import load_dotenv

from src.utils.log_utils import configure_logging

load_dotenv()
configure_logging()

from src.expr.expr_runner import ExperimentRunner


async def main():
    conf_path = "configs/chunk.yaml"
    runner = ExperimentRunner(conf_path)
    await runner.run()


if __name__ == '__main__':
    asyncio.run(main())
