from openai.types import CompletionUsage

from src.store.dp_repo_new import Datapoint
from src.store.state import TokenUsage


def record_usage(stage, dps: list[Datapoint], usage: CompletionUsage | None):
    if not stage.track or usage is None:
        return
    share = len(dps)
    remote = stage.model == stage.conf.models.sql_gen
    for d in dps:
        token_usage = TokenUsage(
            input=usage.prompt_tokens / share,
            output=usage.completion_tokens / share,
            model=stage.model,
            remote=remote,
        )
        d.state.token_trace.append(token_usage)
