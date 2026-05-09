import json

import pytest

from src.conf.expr_conf_tpl import ExperimentConfig, ModelsConfig
from src.pipeline.pipes.new.add_schema_items import AddSchemaItems
from src.store.dp_repo import Datapoint


@pytest.fixture
def conf():
    models_conf = ModelsConfig(
        linking="openai/gpt-oss-120b:nitro",
        sql_gen="openai/gpt-oss-120b:nitro",
    )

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
        x3="x3",
    )


@pytest.mark.asyncio
async def test_add_schema_items_process(conf, tmp_path, monkeypatch):
    stage = AddSchemaItems(conf)
    dp = Datapoint(
        eid="test_eid",
        did="test_did",
        input={
            "db_id": "school",
            "question": "List all students and their courses.",
        },
        state={},
    )

    updated_dp = await stage.process(dp)

    assert "schema_items" in updated_dp.state

    items = updated_dp.state["schema_items"]

    assert "TABLE:[students]" in items
    assert "COLUMN:[students].[sid]" in items
    assert "TABLE:[enrollments]" in items
    assert "TABLE:[courses]" in items
