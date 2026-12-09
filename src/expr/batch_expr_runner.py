
from src.conf.expr_conf_tpl import ExperimentConfig, ExperimentConfigTemplate
from src.expr.expr_debug import report_dps_scores
from src.scores.metrics import get_metrics
from src.pipeline.pipe_factory import PipelineFactory
from src.pipeline.pipeline import BatchPipeline
from src.store.dp_repo_new import DatapointRepositoryNew, Datapoint
from src.utils.json_utils import read_json
from src.utils.time_utils import timed


def get_confs(conf_path) -> list[ExperimentConfig]:
    data_repo = DatapointRepositoryNew()
    tpl = ExperimentConfigTemplate.load(conf_path)
    return tpl.instances(data_repo)


async def run_all(confs: list[ExperimentConfig]):
    total = len(confs)
    for i, conf in enumerate(confs, 1):
        print(f"Config {i}/{total} started: {conf.idx}")
        runner = PipeRunner(conf)
        await runner.run()
        print(f"Config {i}/{total} finished: {conf.idx}")


def batch_dps(dps: list[Datapoint], batch_size: int) -> list[list[Datapoint]]:
    batch_dict = dict()
    for dp in dps:
        batch_idx = dp.order // batch_size
        batch_dict.setdefault(batch_idx, []).append(dp)
    return list(batch_dict.values())


class PipeRunner:
    conf: ExperimentConfig
    data_repo: DatapointRepositoryNew
    pipe: BatchPipeline

    def __init__(self, conf: ExperimentConfig):
        self.conf = conf
        self.pipe = PipelineFactory().get_pipeline(self.conf)

    @timed
    async def run(self):
        data_repo = DatapointRepositoryNew()

        await self.pipe.run_all(self.conf.dp_ids)

        if self.conf.report:
            await self.report()

        # dps = data_repo.read_ids(self.conf.dp_ids, OVERRIDE_STAGE)

        # batches = batch_dps(dps, self.conf.batch_size)

        # for i, batch in enumerate(batches):
        #     print(i, list(map(lambda d: d.input.idx, batch)))

    def filter_dps(self, dps: list[Datapoint]) -> list[Datapoint]:
        data = read_json("data/bird_300_alt_v2/questions.json")
        ids = set(map(lambda d: d['idx'], data))
        dps = list(filter(lambda d: "bird_" in d.input.idx in ids, dps))
        return dps

    async def report(self):
        repo = DatapointRepositoryNew()
        dps = repo.read_ids(self.conf.dp_ids, len(self.pipe.stages) - 1)
        metrics = get_metrics(self.conf.metrics)
        report_dps_scores(dps, metrics)
