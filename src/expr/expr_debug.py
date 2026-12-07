import pandas as pd
from pandas import DataFrame
from rich.console import Console
from rich.table import Table

from src.scores.metrics import METRICS
from src.scores.score_calculator import ScoreCalculator
from src.store.dp_repo_new import Datapoint


def mean_scores(dps: list[Datapoint], scores_df: DataFrame) -> dict[str, float]:
    rows = scores_df.apply(pd.to_numeric, errors="coerce")
    rows["db_id"] = [d.input.db_id for d in dps]
    scores = {}
    for metric in METRICS:
        scores[metric.name] = metric.aggregate(rows)
    return scores


def report_dps_scores(dps: list[Datapoint]):
    score_calculator = ScoreCalculator(METRICS)
    scores_df = score_calculator.calc(dps)
    scores = mean_scores(dps, scores_df)
    na_scores = scores_df.isna().sum().to_dict()

    table = Table(title=f"Scores ({len(dps)} questions)")
    table.add_column("Metric")
    table.add_column("Score", justify="right")
    table.add_column("NAs", justify="right")
    for metric, score in scores.items():
        table.add_row(metric, f"{score:.2f}", str(na_scores[metric]))
    Console().print(table)
    return scores_df
