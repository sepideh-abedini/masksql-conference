import asyncio

from src.conf.expr_conf_tpl import ExperimentConfigTemplate, ExperimentConfig
from src.pipeline.dummy_stages import Stage1, Stage2, Stage3
from src.pipeline.pipeline import Pipeline
from src.store.dp_repo import Datapoint
from src.utils.time_utils import Timer


def get_data(conf: ExperimentConfig) -> list[Datapoint]:
    eid = conf.hash
    dps = []
    for i in range(5):
        dp = Datapoint(eid=eid, did=f"d{i}", input=dict(), output=dict())
        dps.append(dp)
    return dps


def get_pipeline(conf: ExperimentConfig) -> Pipeline:
    p = Pipeline([
        Stage1(),
        Stage2(),
        Stage3()
    ])
    return p


async def run_expr(conf: ExperimentConfig):
    dps = get_data(conf)
    pipe = get_pipeline(conf)
    timer = Timer.start()
    tasks = []
    for dp in dps:
        tasks.append(pipe.run(dp))
    await asyncio.gather(*tasks)
    print(timer.lap())


async def main():
    conf = ExperimentConfigTemplate.load("configs/conf.yaml")
    # print(conf)
    insts = conf.instances()
    for i in insts:
        await run_expr(i)
    # print(len(insts))
    # configure_logging()
    # eid = "e1"
    # dps = []
    #


if __name__ == '__main__':
    asyncio.run(main())
