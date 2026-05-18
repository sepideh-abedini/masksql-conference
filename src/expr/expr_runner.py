import asyncio
import os
import pandas as pd
from tqdm.asyncio import tqdm_asyncio

from src.conf.expr_conf_tpl import ExperimentConfig, ExperimentConfigTemplate, ExperimentPlan
from src.pipeline.pipe_factory import PipelineFactory
from src.pipeline.pipeline import Pipeline
from src.store.conf_repo import ConfigRepository
from src.store.dp_repo import Datapoint, DatapointRepository
from src.utils.async_utils import apply_async
from src.utils.json_utils import read_json
from loguru import logger

from src.utils.time_utils import Timer, timed

LIMIT = int(os.environ.get("LIMIT", "5"))

MAX_CONC = int(os.environ.get("MAX_CONC", "10"))


class ExperimentRunner:
    plan: ExperimentPlan
    conf_repo: ConfigRepository
    data_repo: DatapointRepository

    def __init__(self, conf_path: str):
        tpl = ExperimentConfigTemplate.load(conf_path)
        confs = tpl.instances()
        self.conf_repo = ConfigRepository()
        self.data_repo = DatapointRepository()
        plan = self.conf_repo.read(tpl.idx)
        if plan:
            logger.info(f"Plan exists for {tpl.idx} created@{plan.created}")
        else:
            plan = ExperimentPlan(idx=tpl.idx, template=tpl, confs=confs)
            self.conf_repo.create(plan)
            logger.info(f"New plan created for {tpl.idx}")
        logger.info(f"Using plan: {plan.idx}")
        for conf in plan.confs:
            logger.info(f"\t Sub confs: {conf.idx}")
        self.plan = plan

    def filter_dps(self, data: list[Datapoint]) -> list[Datapoint]:
        bad_ids = set(read_json("bad_ids.json"))
        # data = list(filter(lambda x: (x.input.idx if isinstance(x, Datapoint) else x['idx']) in bad_ids, data))
        print(f"Data size: {len(data)}")
        return data

    def read_data(self, conf: ExperimentConfig) -> list[Datapoint]:
        data = read_json(conf.questions_path)

        data = self.filter_dps(data)
        data = data[:LIMIT]
        dps = []
        for d in data:
            dp = Datapoint(eid=conf.idx, did=d['idx'], input=d, state=dict())
            dps.append(dp)
        logger.info(f"[{conf.idx}] Num datapoints: {len(dps)}")
        return dps

    def get_pipeline(self, conf: ExperimentConfig) -> Pipeline:
        pipe_factory = PipelineFactory()
        p = pipe_factory.get_pipeline(conf)
        p.validate()
        for i, stage in enumerate(p.stages):
            stage_num = i + 1
            logger.info(f"[{conf.idx}] \t{stage_num}: {stage.name}")
        return p

    @timed
    async def run_expr(self, conf: ExperimentConfig):
        logger.info(f"[{conf.idx}] Running experiment")
        dps = self.read_data(conf)
        pipe = self.get_pipeline(conf)
        # await apply_async(pipe.run, dps, desc="Running pipeline")
        tasks = []
        semaphore = asyncio.Semaphore(10)

        async def run_limited(dp):
            async with semaphore:
                return await pipe.run(dp)

        for dp in dps:
            tasks.append(run_limited(dp))
        results = await tqdm_asyncio.gather(
            *tasks,
            total=len(tasks),
            desc="Processing",
        )
        # await asyncio.gather(*tasks)

    async def run(self):
        for conf in self.plan.confs:
            await self.run_expr(conf)

    async def report(self):
        for conf in self.plan.confs:
            dps = self.data_repo.list_expr_dps(conf.idx)
            dps = self.filter_dps(dps)
            print("DPS for report:", len(dps))
            states = list(map(lambda dp: dp.state.dict(), dps))
            df = pd.DataFrame(states)
            logger.info(f"Experiment: {conf.idx}")
            logger.info(f"\tFound {len(dps)} datapoints")
            logger.info(df.columns)
            if "exec_acc" in df.columns:
                logger.info(f"\tExec acc: {df['exec_acc'].mean()}")
                logger.info(f"\tExec (non-NA): {df['exec_acc'].notna().sum()}")

            if "rea" in df.columns:
                logger.info(f"\tREA: {df['rea'].mean()}")
                logger.info(f"\tREA (non-NA): {df['rea'].notna().sum()}")
