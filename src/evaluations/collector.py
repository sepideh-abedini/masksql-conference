import os

import pandas as pd
from loguru import logger
from pandas import DataFrame

from src.conf.expr_conf_tpl import ExperimentConfig
from src.env import env
from src.scores.metrics import get_metrics
from src.scores.score_calculator import ScoreCalculator
from src.store.dp_repo_new import Datapoint
from src.utils.json_utils import read_json


class RunCollector:
    def export_path(self, conf: ExperimentConfig, suffix: str) -> str:
        export_dir = os.path.join(env.exports_dir, conf.idx.template_idx)
        return os.path.join(export_dir, f"{conf.idx}{suffix}")

    def identifiers(self, conf: ExperimentConfig) -> DataFrame:
        run_conf = read_json(self.export_path(conf, ".conf.json"))
        run_conf.pop("dp_ids")
        run_conf.pop("metrics", None)
        run = run_conf.pop("idx")
        identifiers = pd.json_normalize(run_conf)
        identifiers.insert(0, "run", run)
        return identifiers

    def frame(self, conf: ExperimentConfig) -> DataFrame:
        path = self.export_path(conf, ".json")
        rows = read_json(path)
        logger.debug(f"Read {len(rows)} rows from {path}")
        dps = []
        for row in rows:
            dp = Datapoint.model_validate(row)
            dps.append(dp)
        metrics = get_metrics(conf.metrics)
        calculator = ScoreCalculator(metrics)
        scores = calculator.calc(dps)
        for metric in metrics:
            if metric.numeric:
                scores[metric.name] = pd.to_numeric(scores[metric.name], errors="coerce")
        frame = scores.reset_index(names="question")
        frame.insert(1, "db_id", [d.input.db_id for d in dps])
        identifiers = self.identifiers(conf)
        for position, column in enumerate(identifiers.columns):
            frame.insert(position, column, identifiers.at[0, column])
        return frame

    def collect(self, confs: list[ExperimentConfig]) -> DataFrame:
        frames = []
        for conf in confs:
            frame = self.frame(conf)
            frames.append(frame)
        return pd.concat(frames, ignore_index=True)
