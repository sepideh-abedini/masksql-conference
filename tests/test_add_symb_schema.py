import pytest
from src.pipeline.pipes.new.add_symb_schema import AddSymbolicSchema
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
            db_schema=schema.to_yaml(),
            schema_items=[
                "TABLE:[students]",
                "COLUMN:[students].[sid]",
                "COLUMN:[students].[firstname]"
            ],
            actual_to_symbol={
                "[students]": "[T1]",
                "[students].[sid]": "[C1]",
                "[students].[firstname]": "[C2]"
            }
        )
    )

@pytest.mark.asyncio
async def test_add_symbolic_schema(conf, dp):
    stage = AddSymbolicSchema(conf)
    updated_dp = await stage.process_single(dp)
    
    assert updated_dp.state.symbolic_schema is not None
    symb_schema = DatabaseSchema.from_yaml(updated_dp.state.symbolic_schema)
    assert "[T1]" in symb_schema.tables
    assert "[C1]" in symb_schema.tables["[T1]"]
    assert "[C2]" in symb_schema.tables["[T1]"]
    
    assert updated_dp.state.symbol_to_actual is not None
    assert updated_dp.state.symbol_to_actual["[T1]"] == "[students]"
    assert updated_dp.state.symbol_to_actual["[C1]"] == "[sid]"
