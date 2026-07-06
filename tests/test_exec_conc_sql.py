import pytest
from src.pipeline.pipes.new.exec_conc_sql import ExecuteConcreteSql
from src.store.dp_repo import Datapoint, InputData
from src.store.state import State
from unittest.mock import patch, MagicMock

@pytest.fixture
def dp():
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
            query="SELECT sid FROM students"
        ),
        state=State(
            concrete_sql="SELECT sid FROM students"
        )
    )

@pytest.mark.asyncio
async def test_execute_concrete_sql(conf, dp):
    with patch("src.pipeline.pipes.new.exec_conc_sql.SqliteFacade") as mock_facade:
        mock_instance = mock_facade.return_value
        mock_instance.exec_query_sync.return_value = ([(1,), (2,)], None)
        
        stage = ExecuteConcreteSql(conf)
        updated_dp = await stage.process_single(dp)
        
        assert updated_dp.state.pre_repair_acc == 1
        assert updated_dp.state.pre_repair_res == [(1,), (2,)]
        assert updated_dp.state.pre_repair_err == ""
