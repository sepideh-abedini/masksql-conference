import re

import pandas as pd
from pandas import DataFrame
from pandas._libs.missing import NAType

from src.scores.metric import Metric
from src.store.dp_repo_new import Datapoint
from src.utils.json_utils import read_json

ALL_TABLES_PATH = "data/all_tables.json"
TOP_K = 5
PAD_LABEL = re.compile(r"^pad_(table|col)_\d+$")


def normalize(text: str) -> str:
    return text.strip().lower()


def normalize_label(label: str) -> str:
    name = re.sub(r"[\[\]]", "", label)
    return name.split(".")[-1].lower()


class TokenReconAccuracy(Metric):
    def _calc_internal(self, dp: Datapoint) -> float | NAType:
        gold = dp.state.symbol_to_actual_list
        guesses = dp.state.tra_topk_dict
        symbols = set(gold) & set(guesses)
        if not symbols:
            return pd.NA
        correct = 0
        for symbol in symbols:
            top1 = normalize(str(guesses[symbol][0]))
            gold_terms = {normalize(term) for term in gold[symbol]}
            if top1 in gold_terms:
                correct += 1
        return correct / len(symbols)


class SchemaReconAccuracy(Metric):
    def _calc_internal(self, dp: Datapoint) -> float | NAType:
        gold = dp.state.symbol_to_actual
        guesses = dp.state.schema_label_dict
        symbols = set()
        for symbol, label in gold.items():
            if "." not in symbol and not PAD_LABEL.match(normalize_label(label)) and symbol in guesses:
                symbols.add(symbol)
        if not symbols:
            return pd.NA
        correct = 0
        for symbol in symbols:
            top_k = {normalize_label(str(g)) for g in guesses[symbol][:TOP_K]}
            if normalize_label(gold[symbol]) in top_k:
                correct += 1
        return correct / len(symbols)


class DomainInferenceAccuracy(Metric):
    def __init__(self):
        super().__init__()
        tables = read_json(ALL_TABLES_PATH)
        self.domains = {t["db_id"]: t["domain"] for t in tables}

    def _calc_internal(self, dp: Datapoint) -> float | NAType:
        guesses = dp.state.domain_attack
        if not guesses:
            return pd.NA
        gold = self.domains[dp.input.db_id]
        return float(normalize(guesses[0]) == normalize(gold))

    def aggregate(self, rows: DataFrame) -> float:
        domains = rows["db_id"].map(self.domains)
        per_domain = rows[self.name].groupby(domains).mean()
        return per_domain.mean()
