import pytest
from src.pipeline.pipes.new.repair_sql import RepairSQL
from src.store.dp_repo import Datapoint, InputData
from src.store.state import State
from unittest.mock import patch, AsyncMock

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
            query="SELECT sid FROM students WHERE firstname = 'John'"
        ),
        state=State(
            db_schema_orig="[students] : [sid], [firstname]",
            concrete_sql="SELECT sid FROM students WHERE firstname = 'John'",
            pre_repair_err="Some SQL error",
            pre_repair_res=[]
        )
    )

@pytest.mark.asyncio
async def test_repair_sql(conf, dp):
    with patch("src.pipeline.pipes.llm.prompt_stage.send_prompt", new_callable=AsyncMock) as mock_send:
        mock_send.return_value = "```sql\nSELECT sid FROM students WHERE firstname = 'John'\n```"
        
        stage = RepairSQL(conf)
        updated_dp = await stage.process_single(dp)
        
        assert updated_dp.state.pred_sql is not None
        assert "SELECT" in updated_dp.state.pred_sql.upper()
