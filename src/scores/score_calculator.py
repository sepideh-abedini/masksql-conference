import pandas as pd
from pandas import DataFrame

from src.scores.metric import Metric
from src.store.dp_repo_new import Datapoint


class ScoreCalculator:
    metrics: list[Metric]

    def __init__(self, metrics: list[Metric]):
        self.metrics = metrics

    def calc(self, dps: list[Datapoint]) -> DataFrame:
        score_data = []
        for dp in dps:
            scores: dict = {'idx': dp.input.idx}
            for metric in self.metrics:
                score = metric.calc(dp)
                scores[metric.name] = score
            score_data.append(scores)

        df = pd.DataFrame(score_data).set_index('idx')
        return df
