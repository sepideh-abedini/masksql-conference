from rich.console import Console
from rich.table import Table

from src.scores.attack_metrics import DomainInferenceAccuracy
from src.scores.metrics import METRICS
from src.scores.score_calculator import ScoreCalculator
from src.store.dp_repo_new import Datapoint


def report_dps_scores(dps: list[Datapoint]):
    score_calculator = ScoreCalculator(METRICS)
    scores_df = score_calculator.calc(dps)

    scores = scores_df.mean().to_dict()
    for metric in METRICS:
        if isinstance(metric, DomainInferenceAccuracy):
            scores[metric.name] = metric.macro(dps, scores_df[metric.name])
    na_scores = scores_df.isna().sum().to_dict()

    table = Table(title=f"Scores ({len(dps)} questions)")
    table.add_column("Metric")
    table.add_column("Score", justify="right")
    table.add_column("NAs", justify="right")
    for metric, score in scores.items():
        table.add_row(metric, f"{score:.2f}", str(na_scores[metric]))
    Console().print(table)
    return scores_df
