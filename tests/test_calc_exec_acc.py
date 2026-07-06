import pytest
from src.pipeline.pipes.new.calc_exec_acc import CalcExecAcc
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
            pred_sql="SELECT sid FROM students"
        )
    )

@pytest.mark.asyncio
async def test_calc_exec_acc(conf, dp):
    with patch("src.pipeline.pipes.new.calc_exec_acc.SqliteFacade") as mock_facade:
        mock_instance = mock_facade.return_value
        # Mocking same result for gold and pred
        mock_instance.exec_query_sync.side_effect = [
            ([(1,), (2,)], None), # Gold
            ([(1,), (2,)], None)  # Pred
        ]
        
        stage = CalcExecAcc(conf)
        updated_dp = await stage.process_single(dp)
        
        assert updated_dp.state.exec_acc == 1
        assert updated_dp.state.gold_res == [(1,), (2,)]
        assert updated_dp.state.pred_res == [(1,), (2,)]
