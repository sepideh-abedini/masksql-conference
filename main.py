import asyncio
import os
from dotenv import load_dotenv
from loguru import logger

load_dotenv()

from src.conf.expr_conf_tpl import ExperimentConfigTemplate, ExperimentConfig, ExperimentPlan
from src.pipeline.pipe_factory import PipelineFactory
from src.pipeline.pipeline import Pipeline
from src.store.conf_repo import ConfigRepository
from src.store.dp_repo import Datapoint
from src.utils.json_utils import read_json
from src.utils.log_utils import configure_logging
from src.utils.time_utils import Timer

LIMIT = int(os.environ.get("LIMIT", "5"))


def get_data(conf: ExperimentConfig) -> list[Datapoint]:
    data = read_json(conf.questions_path)
    data = data[:LIMIT]
    dps = []
    for d in data:
        dp = Datapoint(eid=conf.idx, did=d['idx'], input=d, state=dict())
        dps.append(dp)
    return dps


def get_pipeline(conf: ExperimentConfig) -> Pipeline:
    pipe_factory = PipelineFactory()
    p = pipe_factory.get_pipeline(conf)
    return p


async def run_expr(conf: ExperimentConfig):
    logger.info(f"[{conf.idx}] Running experiment")
    dps = get_data(conf)
    logger.info(f"[{conf.idx}] Num datapoints: {len(dps)}")
    pipe = get_pipeline(conf)
    logger.info(f"[{conf.idx}] Pipeline [{len(pipe.stages)}]:")
    for i, stage in enumerate(pipe.stages):
        logger.info(f"[{conf.idx}] \t{i}: {stage.name}")
    timer = Timer.start()
    tasks = []
    for dp in dps:
        tasks.append(pipe.run(dp))
    await asyncio.gather(*tasks)
    logger.info(timer.lap())


async def plan_conf():
    tpl = ExperimentConfigTemplate.load("configs/conf.yaml")
    confs = tpl.instances()
    conf_repo = ConfigRepository()
    plan = conf_repo.read(tpl.idx)
    if plan:
        logger.info(f"Plan exists for {tpl.idx} created@{plan.created}")
    else:
        plan = ExperimentPlan(idx=tpl.idx, template=tpl, confs=confs)
        conf_repo.create(plan)
        logger.info(f"New plan created for {tpl.idx}")
    logger.info(f"Using plan: {plan.idx}")
    for conf in plan.confs:
        logger.info(f"\t Sub confs: {conf.idx}")
    return plan


async def main():
    plan = await plan_conf()
    for conf in plan.confs:
        await run_expr(conf)


if __name__ == '__main__':
    configure_logging()
    asyncio.run(main())
