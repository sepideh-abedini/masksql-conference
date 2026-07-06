import pytest
from src.pipeline.pipes.new.symb_table import AddSymbolTable
from src.db.schema_repo import DatabaseSchema
from src.store.dp_repo import Datapoint, InputData
from src.store.state import State

@pytest.fixture
def dp():
    schema = DatabaseSchema(
        tables={
            "[students]": {
                "[sid]": {"type": "number"},
                "[firstname]": {"type": "text"}
            }
        }
    )
    return Datapoint(
        eid="test_eid",
        did="test_did",
        input=InputData(
            idx='test_1',
            db_id="school",
            question="",
            evidence="",
            gold_schema_links={},
            gold_value_links={},
            query=""
        ),
        state=State(
            db_schema=schema.to_yaml()
        )
    )

@pytest.mark.asyncio
async def test_add_symbol_table(conf, dp):
    stage = AddSymbolTable(conf)
    updated_dp = await stage.process_single(dp)
    
    mapping = updated_dp.state.actual_to_symbol
    assert mapping is not None
    assert "[students]" in mapping
    assert mapping["[students]"] == "[T1]"
    assert "[students].[firstname]" in mapping
    assert mapping["[students].[firstname]"] == "[C1]"
    assert "[students].[sid]" in mapping
    assert mapping["[students].[sid]"] == "[C2]"
