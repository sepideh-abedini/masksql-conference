from pandas import DataFrame

from src.conf.expr_conf_tpl import ExperimentPlan
from src.pipeline.pipeline_bak import Pipeline
from src.scores.attack_metrics import DomainInferenceAccuracy
from src.scores.metrics import METRICS
from src.scores.score_calculator import ScoreCalculator
from src.store.dp_repo_new import Datapoint, DatapointRepositoryNew


def report_dps_scores(dps: list[Datapoint]):
    print("DPS for report:", len(dps))
    score_calculator = ScoreCalculator(METRICS)
    scores_df = score_calculator.calc(dps)

    scores = scores_df.mean().to_dict()
    for metric in METRICS:
        if isinstance(metric, DomainInferenceAccuracy):
            scores[metric.name] = metric.macro(dps, scores_df[metric.name])
    na_scores = scores_df.isna().sum().to_dict()

    print("DPs Count:", len(dps))
    for metric, score in scores.items():
        print(f"{metric}: {score}, NAs:{na_scores[metric]}")
    return scores_df