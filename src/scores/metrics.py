from pandas import DataFrame

from src.prompts.workshop.schema_link_prompt_workshop_iterative import SCHEMA_LINK_PROMPT_ITERATIVE
from src.scores.attack_metrics import TokenReconAccuracy, DomainInferenceAccuracy, SchemaReconAccuracy
from src.scores.masking_recall import MaskingRecall
from src.scores.metric import Metric
from src.scores.query_category import QueryCategory
from src.scores.usage_metrics import RemoteTokenUsage, TotalLatency, TotalTokenUsage
from src.store.dp_repo_new import Datapoint


def normalize_value(value: str) -> str:
    return value.lower().strip("'").strip('"').strip()


class ValueRecall(Metric):
    gold = True


    def _calc_internal(self, dp: Datapoint) -> float:
        gold_values = dp.input.gold_value_links.keys()
        values = dp.state.values

        if len(gold_values) == 0:
            return 1.0
        gold_values = set(map(normalize_value, gold_values))
        values = set(map(normalize_value, values))

        recalled = gold_values.intersection(values)
        recall = len(recalled) / len(gold_values)
        return recall


class SchemaLinkRecall(Metric):
    gold = True


    def _calc_internal(self, dp: Datapoint) -> float:
        gold_terms = dp.input.gold_schema_links.keys()
        pred_terms = dp.state.schema_links.keys()

        if len(gold_terms) == 0:
            return 1.0
        gold_terms = set(map(normalize_value, gold_terms))
        pred_terms = set(map(normalize_value, pred_terms))

        recalled = gold_terms.intersection(pred_terms)
        recall = len(recalled) / len(gold_terms)
        return recall


class ExecAcc(Metric):
    gold = True


    def _calc_internal(self, dp: Datapoint) -> float:
        ea = dp.state.exec_acc
        return ea


class SchemaReid(Metric):

    def _calc_internal(self, dp: Datapoint) -> float:
        if dp.state.schema_attack.attacker_choice == dp.state.schema_attack.gold_choice:
            return 1.0
        return 0


class SchemaReidAdvantage(SchemaReid):
    def aggregate(self, rows: DataFrame) -> float:
        sia = rows[SchemaReid.__name__].mean()
        pool = rows["schema_options_limit"].iloc[0]
        chance = 1 / pool
        return (sia - chance) / (1 - chance)


METRICS = [
    ExecAcc,
    SchemaReid,
    TokenReconAccuracy,
    DomainInferenceAccuracy,
    SchemaReconAccuracy,
    MaskingRecall,
    RemoteTokenUsage,
    TotalTokenUsage,
    TotalLatency,
]

AVAILABLE = {metric.__name__: metric for metric in [*METRICS, QueryCategory]}


def get_metrics(names: list[str] | None) -> list[Metric]:
    classes = METRICS
    if names is not None:
        classes = [AVAILABLE[name] for name in names]
    return [metric_class() for metric_class in classes]
