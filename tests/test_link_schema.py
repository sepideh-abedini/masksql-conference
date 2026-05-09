import json
import pytest
from src.pipeline.pipes.new.link_schema import LinkSchema
from src.pipeline.pipes.new.add_schema_items import AddSchemaItems
from src.conf.expr_conf_tpl import ExperimentConfig, ModelsConfig
from src.store.dp_repo import Datapoint

@pytest.fixture
def conf():
    models_conf = ModelsConfig(linking="openai/gpt-oss-120b:nitro", sql_gen="openai/gpt-oss-120b:nitro")
    conf = ExperimentConfig(
        idx="test_idx",
        pipe="test_pipe",
        ds="bird_300_alt",
        f1="f1",
        f2="f2",
        f3="f3",
        models=models_conf,
        x1="x1",
        x2="x2",
        x3="x3"
    )
    return conf

@pytest.mark.asyncio
async def test_link_schema_process(conf):
    add_items_stage = AddSchemaItems(conf)
    stage = LinkSchema(conf)
    
    with open(conf.questions_path) as f:
        questions = json.load(f)
    
    q = questions[0]
    dp = Datapoint(
        eid="test_eid",
        did=q["idx"],
        input={"db_id": q["db_id"], "question": q["question"]},
        state={"values": []}
    )
    
    # First add schema items
    dp = await add_items_stage.process(dp)
    
    # Then link schema
    updated_dp = await stage.process(dp)
    
    assert "schema_links" in updated_dp.state
    links = updated_dp.state["schema_links"]
    
    assert isinstance(links, dict)
    
    for k, v in links.items():
        assert k.lower() in dp.input["question"].lower()
        if isinstance(v, list):
            for item in v:
                assert item in dp.state["schema_items"]
        else:
            assert v in dp.state["schema_items"]
