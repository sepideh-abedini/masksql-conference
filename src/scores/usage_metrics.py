from src.scores.metric import Metric
from src.store.dp_repo_new import Datapoint


class TotalTokenUsage(Metric):
    def _calc_internal(self, dp: Datapoint) -> float:
        total = 0.0
        for usage in dp.state.token_trace:
            total += usage.input + usage.output
        return total


class RemoteTokenUsage(Metric):
    def _calc_internal(self, dp: Datapoint) -> float:
        total = 0.0
        for usage in dp.state.token_trace:
            if usage.remote:
                total += usage.input + usage.output
        return total


class TotalLatency(Metric):
    def _calc_internal(self, dp: Datapoint) -> float:
        total = 0.0
        for latency in dp.state.latency_trace:
            total += latency.seconds
        return total
