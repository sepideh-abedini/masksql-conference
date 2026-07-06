import pytest
from src.pipeline.pipes.new.det_mask import AddSymbolicQuestion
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
            question="What is the sid of the student named John?",
            evidence="",
            gold_schema_links={},
            gold_value_links={},
            query=""
        ),
        state=State(
            schema_links={
                "student": "TABLE:[students]",
                "sid": "COLUMN:[students].[sid]"
            },
            db_id_refs=[],
            value_links={
                "John": "[students].[firstname]"
            },
            actual_to_symbol={
                "[students]": "[T1]",
                "[students].[sid]": "[C1]",
                "[students].[firstname]": "[C2]"
            }
        )
    )

@pytest.mark.asyncio
async def test_add_symbolic_question(conf, dp):
    stage = AddSymbolicQuestion(conf)
    updated_dp = await stage.process_single(dp)
    
    assert updated_dp.state.symbolic_question is not None
    # John is replaced by [V1], student by [T1], sid by [C1]
    # And evidence "[V1] is a value of the column [C2]" is appended
    assert "[V1]" in updated_dp.state.symbolic_question
    assert "[T1]" in updated_dp.state.symbolic_question
    assert "[C1]" in updated_dp.state.symbolic_question
    assert "[V1] is a value of the column [C2]" in updated_dp.state.symbolic_question
    
    assert updated_dp.state.symbol_to_value["[V1]"] == "John"
