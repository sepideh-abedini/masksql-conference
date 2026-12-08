from src.scores.metric import Metric
from src.store.dp_repo_new import Datapoint


def similar(a: str, b: str) -> bool:
    a = a.lower()
    b = b.lower()
    return a == b


class MaskingRecall(Metric):
    gold = True

    def _calc_internal(self, dp: Datapoint) -> float:
        gold_value_links = dp.input.gold_value_links
        assert gold_value_links is not None
        gold_schema_links = dp.input.gold_schema_links
        assert gold_schema_links is not None
        gold_masked_terms = set(gold_value_links.keys()).union(gold_schema_links.keys())
        assert dp.state.symbol_to_actual_list is not None
        pred_terms = sum(dp.state.symbol_to_actual_list.values(), [])

        if len(gold_masked_terms) == 0:
            return 1.0

        covered_terms = set()
        for gold_term in gold_masked_terms:
            for pred_term in pred_terms:
                if (
                    similar(gold_term, pred_term)
                    or gold_term.lower() in pred_term.lower()
                ):
                    covered_terms.add(gold_term)
                    break
        return len(covered_terms) / len(gold_masked_terms)
