import os
from argparse import ArgumentParser, Namespace

from loguru import logger
from rich.console import Console

from src.cli.dry_run import DryRun
from src.conf.expr_conf_tpl import ExperimentConfig
from src.env import env
from src.expr.expr_debug import report_dps_scores
from src.scores.metrics import get_metrics
from src.store.dp_repo_new import Datapoint
from src.utils.json_utils import read_json


class Report(DryRun):
    name = "report"
    help = "Show scores from the exported results of a run"
    config_required = False

    def __init__(self, args: Namespace):
        super().__init__(args)
        export_dir = os.path.join(env.exports_dir, self.conf.idx.template_idx)
        self.export_path = os.path.join(export_dir, f"{self.conf.idx}.json")
        self.conf_path = os.path.join(export_dir, f"{self.conf.idx}.conf.json")
        self.dps: list[Datapoint] = []

    @classmethod
    def add_arguments(cls, parser: ArgumentParser):
        cls.add_config(parser)

    def load(self):
        exported_conf = read_json(self.conf_path)
        self.conf = ExperimentConfig.model_validate(exported_conf)
        for row in read_json(self.export_path):
            dp = Datapoint.model_validate(row)
            self.dps.append(dp)

    def question_count(self) -> int:
        return len(self.dps)

    def run(self):
        if not os.path.exists(self.export_path):
            logger.error(f"No export at {self.export_path}, run the config first")
            return
        self.load()
        if not self.dps:
            logger.error(f"Export {self.export_path} has no datapoints")
            return
        settings = self.settings()
        Console().print(settings)
        metrics = get_metrics(self.conf.metrics)
        report_dps_scores(self.dps, metrics)
