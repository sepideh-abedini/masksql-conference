import asyncio

from dotenv import load_dotenv

load_dotenv()

from src.conf.expr_conf_tpl import ExperimentConfigTemplate
from src.pipeline.pipes.experimental.construct_sql import ConstructSql
from src.store.dp_repo import DatapointRepository


async def main():
    idx = "mask-new:0:bird_1178"
    repo = DatapointRepository()
    dp = repo.read(idx)
    conf_tpl = ExperimentConfigTemplate.load("configs/mask-new.yaml")
    conf = conf_tpl.instances()[0]
    step = ConstructSql(conf)
    result = await step.process(dp)
    # print(dp.state.db_schema)
    print(result.state.concrete_sql)


if __name__ == '__main__':
    asyncio.run(main())
