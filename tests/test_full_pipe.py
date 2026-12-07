from itertools import product

import pytest
import yaml

from src.expr.batch_expr_runner import PipeRunner, get_confs
from src.scores.metrics import get_metrics
from src.scores.score_calculator import ScoreCalculator
from src.store.dp_repo_new import DatapointRepositoryNew

BASE_CONF = "tests/full_test_conf.yaml"
GOLD = [False, True]
PAD = [False, True]
MASKING = ["abs", "hash", "dp", "fpe"]
COMBOS = list(product(GOLD, PAD, MASKING))
METRICS = get_metrics(None)
METRIC_NAMES = [metric.name for metric in METRICS]


class ComboConf:
    def __init__(self, gold: bool, pad: bool, masking: str):
        self.flags = {"gold": gold, "pad": pad, "masking": masking, "attacks": True}
        self.idx = f"full-test-{gold}-{pad}-{masking}"

    def write(self, folder) -> str:
        with open(BASE_CONF) as f:
            conf = yaml.safe_load(f)
        conf["idx"] = self.idx
        conf["static"].update(self.flags)
        path = folder / "conf.yaml"
        path.write_text(yaml.safe_dump(conf))
        return str(path)


@pytest.mark.vcr
@pytest.mark.asyncio
@pytest.mark.parametrize("gold,pad,masking", COMBOS)
async def test_full_pipe(tmp_path, gold, pad, masking):
    combo = ComboConf(gold, pad, masking)
    conf_path = combo.write(tmp_path)
    confs = get_confs(conf_path)
    runner = PipeRunner(confs[0])
    await runner.run()
    last_stage = len(runner.pipe.stages) - 1
    repo = DatapointRepositoryNew()
    dps = repo.read_ids(runner.conf.dp_ids, last_stage)
    calculator = ScoreCalculator(METRICS)
    scores = calculator.calc(dps)
    assert all(d.stage == last_stage for d in dps)
    assert scores[METRIC_NAMES].notna().all().all()
