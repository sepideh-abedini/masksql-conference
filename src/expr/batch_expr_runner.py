import os
import sys

from src.conf.expr_conf_tpl import ExperimentConfig, ExperimentConfigTemplate
from src.pipeline.batch_pipeline import BatchPipeline
from src.pipeline.pipe_factory import PipelineFactory
from src.pipeline.pipeline import Pipeline
from src.store.dp_repo_new import DatapointRepositoryNew, Datapoint
from src.utils.async_utils import apply_async
from src.utils.time_utils import timed

MAX_CONC = int(os.environ.get("MAX_CONC", "10"))

OVERRIDE_STAGE = int(os.environ.get('OVERRIDE_STAGE', sys.maxsize))


def get_conf(conf_path):
    data_repo = DatapointRepositoryNew()
    tpl = ExperimentConfigTemplate.load(conf_path)
    confs = tpl.instances(data_repo)
    return confs[0]


class PipeRunner:
    conf: ExperimentConfig
    data_repo: DatapointRepositoryNew
    pipe: Pipeline
    batch_pipe: BatchPipeline

    def __init__(self, conf_path: str):
        self.conf = get_conf(conf_path)
        self.pipe = PipelineFactory().get_pipeline(self.conf)

    def batch_dps(self, dps) -> list[Datapoint]:
        pass

    @timed
    async def run(self):
        data_repo = DatapointRepositoryNew()

        dps = data_repo.read_ids(self.conf.dp_ids, OVERRIDE_STAGE)

        await self.pipe.run_all(dps)

        dps = data_repo.read_ids(self.conf.dp_ids, OVERRIDE_STAGE)

        batch_dps = self.batch_dps(dps)

        await self.report()

    async def report(self):
        repo = DatapointRepositoryNew()
        last_stage = len(self.pipe.stages)
        dps = repo.list_expr_dps(self.conf.idx.serialize_to_string(), last_stage)
        for dp in dps:
            print(dp.idx, dp.state.free_text)
        print("DPS: ", len(dps))
