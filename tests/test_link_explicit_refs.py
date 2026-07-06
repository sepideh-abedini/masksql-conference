import pytest
from src.pipeline.pipes.new.link_explicit_refs import LinkExplicitRefs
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
                "student": "TABLE:[students]",
                "sid": "COLUMN:[students].[sid]"
            },
            gold_value_links={},
            query="SELECT sid FROM students WHERE firstname = 'John'"
        ),
        state=State(
            schema_items=[
                "TABLE:[students]",
                "COLUMN:[students].[sid]",
                "COLUMN:[students].[firstname]"
            ],
            values=["John"],
            schema_links=dict()
        )
    )


@pytest.mark.asyncio
async def test_link_explicit_refs(conf, dp):
    stage = LinkExplicitRefs(conf)
    updated_dp = await stage.process_single(dp)

    assert updated_dp.state.explicit_links is not None
    assert "student" in updated_dp.state.explicit_links
    assert updated_dp.state.explicit_links["student"] == "TABLE:[students]"
    assert "sid" in updated_dp.state.explicit_links
    assert updated_dp.state.explicit_links["sid"] == "COLUMN:[students].[sid]"

    assert updated_dp.state.schema_links["student"] == "TABLE:[students]"
    assert updated_dp.state.schema_links["sid"] == "COLUMN:[students].[sid]"
