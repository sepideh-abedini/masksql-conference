import json
import pytest
from unittest.mock import patch, AsyncMock
from src.pipeline.pipes.covered.detect_values import DetectValues
from src.conf.expr_conf_tpl import ExperimentConfig, ModelsConfig
from src.store.dp_repo import Datapoint


@pytest.fixture
def conf():
    models_conf = ModelsConfig(linking="openai/gpt-oss-120b:nitro", sql_gen="openai/gpt-oss-120b:nitro")
    conf = ExperimentConfig(
        idx="test_idx",
        pipe="test_pipe",
        ds="bird_300_alt",
        f1="f1",
        f2="f2",
        f3="f3",
        models=models_conf,
        x1="x1",
        x2="x2",
        x3="x3"
    )
    return conf


@pytest.mark.asyncio
async def test_detect_values_full_call(conf):
    with open(conf.questions_path) as f:
        questions = json.load(f)
    
    # bird_164: "Who wrote the book with the id 12?  "
    q = questions[0]
    dp = Datapoint(
        eid="test_eid",
        did=q["idx"],
        input={"db_id": q["db_id"], "question": q["question"]},
        state={"schema_items": []}
    )

    stage = DetectValues(conf)

    updated_dp = await stage.process(dp)
    assert 'values' in updated_dp.state, 'values not in state'
    # For question "Who wrote the book with the id 12?  ", 12 should be detected.
    assert '12' in updated_dp.state['values'], 'incorrect values'
