import pytest
from src.pipeline.pipes.new.pad_step import Padder
from src.db.schema_repo import DatabaseSchema
from src.store.dp_repo import Datapoint, InputData
from src.store.state import State
from unittest.mock import patch, MagicMock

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
async def test_padder(conf, dp):
    with patch("src.pipeline.pipes.new.pad_step.Padder.read_schemas") as mock_read, \
         patch("src.pipeline.pipes.new.pad_step.Padder.calc_cover") as mock_calc:
        
        mock_read.return_value = {}
        mock_calc.return_value = [2, 5]
        
        stage = Padder(conf)
        updated_dp = await stage.process_single(dp)
        
        assert updated_dp.state.db_schema is not None
        assert updated_dp.state.db_schema_orig is not None
        
        # Verify that it's still a valid schema
        padded_schema = DatabaseSchema.from_yaml(updated_dp.state.db_schema)
        assert "[students]" in padded_schema.tables
