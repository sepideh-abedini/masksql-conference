import pytest
from src.pipeline.pipes.new.link_db_id import LinkDbId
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
            question="How many students are in the school",
            evidence="",
            gold_schema_links={},
            gold_value_links={},
            query=""
        ),
        state=State(
            schema_links={"student": "TABLE:[students]"},
            value_links={}
        )
    )


@pytest.mark.asyncio
async def test_link_db_id(conf, dp):
    stage = LinkDbId(conf)
    updated_dp = await stage.process_single(dp)

    assert updated_dp.state.db_id_refs is not None
    assert "school" in updated_dp.state.db_id_refs
