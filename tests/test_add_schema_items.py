import pytest

from src.pipeline.pipes.new.add_schema_items import AddSchemaItems
from src.store.dp_repo import Datapoint, InputData


@pytest.fixture
def dp():
    return Datapoint(
        eid="test_eid",
        did="test_did",
        input=InputData(
            idx='test_1',
            db_id="school",
            question="What is the first name of the student with the id 1?",
            evidence="",
            gold_schema_links={
                "first name": "COLUMN:[students].[firstname]",
                "student": "TABLE:[students]",
                "id": "COLUMN:[students].[sid]"
            },
            gold_value_links={
                "1": "[students].[sid]"
            },
            query="SELECT firstname FROM students WHERE sid = 1"
        ),
    )


@pytest.mark.asyncio
async def test_add_schema_items_integration(conf, dp):
    stage = AddSchemaItems(conf)
    updated_dp = await stage.process_single(dp)

    schema_items = updated_dp.state.schema_items

    assert schema_items is not None
    assert isinstance(schema_items, list)

    assert "TABLE:[students]" in schema_items
    assert "TABLE:[enrollments]" in schema_items
    assert "TABLE:[courses]" in schema_items

    assert "COLUMN:[students].[sid]" in schema_items
    assert "COLUMN:[students].[firstname]" in schema_items
    assert "COLUMN:[students].[lastname]" in schema_items
    assert "COLUMN:[students].[*]" in schema_items

    assert "COLUMN:[enrollments].[sid]" in schema_items
    assert "COLUMN:[enrollments].[cid]" in schema_items
    assert "COLUMN:[enrollments].[*]" in schema_items

    assert "COLUMN:[courses].[cid]" in schema_items
    assert "COLUMN:[courses].[name]" in schema_items
    assert "COLUMN:[courses].[*]" in schema_items
