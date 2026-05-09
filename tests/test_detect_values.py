import pytest

from src.pipeline.pipeline import Pipeline
from src.pipeline.pipes.covered.add_schema import AddSchema
from src.pipeline.pipes.covered.detect_values import DetectValues
from src.pipeline.pipes.new.add_schema_items import AddSchemaItems
from src.store.dp_repo import Datapoint, InputData
from src.store.state import State


@pytest.fixture
def dp():
    return Datapoint(
        eid="test_eid",
        did="test_did",
        input=InputData(
            idx='test_1',
            db_id="school",
            question="What is the sid of a student named John?",
            evidence="",
            gold_schema_links={
                "named": "COLUMN:[students].[firstname]",
                "student": "TABLE:[students]",
                "sid": "COLUMN:[students].[sid]"
            },
            gold_value_links={
                "John": "[students].[firstname]"
            },
            query="SELECT sid FROM students WHERE firstname = 'John'"
        ),
        state=State(
        )
    )


@pytest.mark.asyncio
async def test_detect_values(conf, dp):
    stages = [
        AddSchema(conf),
        AddSchemaItems(conf),
        DetectValues(conf),
    ]
    pipe = Pipeline(conf, stages)
    updated_dp = await pipe.run(dp)

    assert updated_dp.state.values is not None
    assert updated_dp.state.values == ['John']
    # For question "Who wrote the book with the id 12?  ", 12 should be detected.
    # assert '12' in updated_dp.state['values'], 'incorrect values'
