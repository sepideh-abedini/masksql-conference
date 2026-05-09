import pytest

from src.conf.expr_conf_tpl import ExperimentConfig, ModelsConfig
from src.pipeline.pipes.new.add_schema_items import AddSchemaItems
from src.pipeline.pipes.new.link_explicit_refs import LinkExplicitRefs
from src.store.dp_repo import Datapoint


@pytest.fixture
def conf():
    models_conf = ModelsConfig(
        linking="openai/gpt-oss-120b:nitro",
        sql_gen="openai/gpt-oss-120b:nitro",
    )

    return ExperimentConfig(
        idx="test_idx",
        pipe="test_pipe",
        ds="bird_300_alt",
        f1="f1",
        f2="f2",
        f3="f3",
        models=models_conf,
        x1="x1",
        x2="x2",
        x3="x3",
    )


@pytest.mark.asyncio
async def test_link_explicit_refs_process(conf):
    add_items_stage = AddSchemaItems(conf)
    stage = LinkExplicitRefs(conf)

    dp = Datapoint(
        eid="test_eid",
        did="school_001",
        input={
            "db_id": "school",
            "question": "What is the first name of the student with the id 1?",
        },
        state={},
    )

    dp = await add_items_stage.process(dp)
    updated_dp = await stage.process(dp)

    assert "explicit_links" in updated_dp.state

    links = updated_dp.state["explicit_links"]

    assert links.get("student") == "TABLE:[students]"
    assert links.get("first name") == "COLUMN:[students].[firstname]"
    assert links.get("id") == "COLUMN:[students].[sid]"


@pytest.mark.asyncio
async def test_link_explicit_refs_plural(conf):
    add_items_stage = AddSchemaItems(conf)
    stage = LinkExplicitRefs(conf)

    dp = Datapoint(
        eid="test_eid",
        did="school_002",
        input={
            "db_id": "school",
            "question": "Show all students",
        },
        state={},
    )

    dp = await add_items_stage.process(dp)
    updated_dp = await stage.process(dp)

    assert "explicit_links" in updated_dp.state

    links = updated_dp.state["explicit_links"]

    assert links.get("students") == "TABLE:[students]"


@pytest.mark.asyncio
async def test_link_explicit_refs_course(conf):
    add_items_stage = AddSchemaItems(conf)
    stage = LinkExplicitRefs(conf)

    dp = Datapoint(
        eid="test_eid",
        did="school_003",
        input={
            "db_id": "school",
            "question": "What is the name of the course with the id 3?",
        },
        state={},
    )

    dp = await add_items_stage.process(dp)
    updated_dp = await stage.process(dp)

    assert "explicit_links" in updated_dp.state

    links = updated_dp.state["explicit_links"]

    assert links.get("course") == "TABLE:[courses]"
    assert links.get("name") == "COLUMN:[courses].[name]"
    assert links.get("id") == "COLUMN:[courses].[cid]"


@pytest.mark.asyncio
async def test_link_explicit_refs_enrollments(conf):
    add_items_stage = AddSchemaItems(conf)
    stage = LinkExplicitRefs(conf)

    dp = Datapoint(
        eid="test_eid",
        did="school_004",
        input={
            "db_id": "school",
            "question": "Show all enrollments",
        },
        state={},
    )

    dp = await add_items_stage.process(dp)
    updated_dp = await stage.process(dp)

    assert "explicit_links" in updated_dp.state

    links = updated_dp.state["explicit_links"]

    assert links.get("enrollments") == "TABLE:[enrollments]"
