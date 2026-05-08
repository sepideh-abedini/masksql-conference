import pytest
import asyncio
from src.pipeline.pipes.schema.add_schema import AddSchema
from src.conf.expr_conf_tpl import ExperimentConfig, ModelsConfig
from src.store.dp_repo import Datapoint


@pytest.fixture
def conf():
    models_conf = ModelsConfig(linking="dummy", sql_gen="dummy")
    return ExperimentConfig(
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


@pytest.fixture
def stage(conf):
    return AddSchema(conf)


@pytest.fixture
def dp():
    return Datapoint(
        eid="test_eid",
        did="test_did",
        input={"db_id": "school"}
    )


@pytest.mark.asyncio
async def test_add_schema_integration(stage, dp):
    updated_dp = await stage.process(dp)

    assert "schema" in updated_dp.state
    assert isinstance(updated_dp.state["schema"], str)

    assert "[students]" in updated_dp.state["schema"]
    assert "[courses]" in updated_dp.state["schema"]
    assert "[enrollments]" in updated_dp.state["schema"]
    assert "[sid]" in updated_dp.state["schema"]
    assert "[cid]" in updated_dp.state["schema"]
