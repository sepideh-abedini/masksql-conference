import pytest
from src.pipeline.pipes.new.unmask import AddConcreteSql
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
            symbol_to_actual={
                "[T1]": "[students]",
                "[T1].[C1]": "[sid]",
                "[C1]": "[sid]",
                "[T1].[C2]": "[firstname]",
                "[C2]": "[firstname]"
            },
            symbol_to_value={
                "[V1]": "John"
            },
            symbolic_sql_repaired="SELECT [C1] FROM [T1] WHERE [C2] = '[V1]'"
        )
    )

@pytest.mark.asyncio
async def test_add_concrete_sql(conf, dp):
    stage = AddConcreteSql(conf)
    updated_dp = await stage.process_single(dp)
    
    assert updated_dp.state.concrete_sql is not None
    # Depending on implementation, it might be students.sid or students.sid
    # Let's check for the core parts
    sql = updated_dp.state.concrete_sql.upper()
    assert "SELECT" in sql
    assert "FROM" in sql
    assert "WHERE" in sql
    assert "STUDENTS" in sql
    assert "SID" in sql
    assert "FIRSTNAME" in sql
    assert "JOHN" in sql
