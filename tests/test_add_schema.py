import pytest

from src.pipeline.pipes.covered.add_schema import AddSchema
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
async def test_add_schema_integration(conf, dp):
    stage = AddSchema(conf)
    updated_dp = await stage.process_single(dp)

    schema = updated_dp.state.db_schema

    assert schema is not None

    assert "[students]" in schema
    assert "[courses]" in schema
    assert "[enrollments]" in schema
    assert "[sid]" in schema
    assert "[cid]" in schema
