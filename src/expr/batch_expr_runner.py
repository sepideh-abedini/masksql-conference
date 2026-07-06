import os
import sys

from src.conf.expr_conf_tpl import ExperimentConfig, ExperimentConfigTemplate
from src.pipeline.pipe_factory import PipelineFactory
from src.pipeline.pipeline import Pipeline
from src.store.dp_repo_new import DatapointRepositoryNew, Datapoint
from src.utils.async_utils import run_async
from src.utils.time_utils import timed

MAX_CONC = int(os.environ.get("MAX_CONC", "10"))

OVERRIDE_STAGE = int(os.environ.get('OVERRIDE_STAGE', sys.maxsize))


def get_conf(conf_path):
    data_repo = DatapointRepositoryNew()
    tpl = ExperimentConfigTemplate.load(conf_path)
    confs = tpl.instances(data_repo)
    return confs[0]


def batch_dps(dps: list[Datapoint], batch_size: int) -> list[list[Datapoint]]:
    batch_dict = dict()
    for dp in dps:
        batch_idx = dp.order // batch_size
        batch_dict.setdefault(batch_idx, []).append(dp)
    return list(batch_dict.values())


class PipeRunner:
    conf: ExperimentConfig
    data_repo: DatapointRepositoryNew
    pipe: Pipeline

    def __init__(self, conf_path: str):
        self.conf = get_conf(conf_path)
        self.pipe = PipelineFactory().get_pipeline(self.conf)

    @timed
    async def run(self):
        data_repo = DatapointRepositoryNew()

        await self.pipe.run_all(self.conf.dp_ids)

        await self.report()

        # dps = data_repo.read_ids(self.conf.dp_ids, OVERRIDE_STAGE)

        # batches = batch_dps(dps, self.conf.batch_size)

        # for i, batch in enumerate(batches):
        #     print(i, list(map(lambda d: d.input.idx, batch)))

    async def report(self):
        repo = DatapointRepositoryNew()
        last_stage = len(self.pipe.stages)
        dps = repo.list_expr_dps(self.conf.idx.serialize_to_string(), last_stage)
        for dp in dps:
            print(dp.idx, dp.state.free_text)
        print("DPS: ", len(dps))
