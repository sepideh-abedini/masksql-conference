import pytest
from unittest.mock import patch, AsyncMock
from src.pipeline.pipes.schema.detect_values import DetectValues
from src.conf.expr_conf_tpl import ExperimentConfig, ModelsConfig
from src.store.dp_repo import Datapoint


@pytest.fixture
def conf():
    models_conf = ModelsConfig(linking="openai/gpt-oss-120b:nitro", sql_gen="openai/gpt-oss-120b:nitro")
    conf = ExperimentConfig(
        idx="test_idx",
        pipe="test_pipe",
        ds="test",
        f1="f1",
        f2="f2",
        f3="f3",
        models=models_conf,
        x1="x1",
        x2="x2",
        x3="x3"
    )
    return conf


@pytest.fixture
def dp():
    dp = Datapoint(
        eid="test_eid",
        did="test_did",
        input={"question": "What is the sid of David?"},
        state={"schema_items": ["COLUMN:[user].[name]"]}
    )
    return dp


@pytest.mark.asyncio
async def test_detect_values_full_call(conf, dp):
    dp = Datapoint(
        eid="test_eid",
        did="test_did",
        input={"question": "What is the sid of John?"},
        state={"schema_items": []}
    )

    stage = DetectValues(conf)

    updated_dp = await stage.process(dp)
    assert 'values' in updated_dp.state, 'values not in state'
    assert updated_dp.state['values'] == ['John'], 'incorrect values'
