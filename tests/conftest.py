import os

import pytest

from src.conf.expr_conf_tpl import ModelsConfig, ExperimentConfig


@pytest.fixture(autouse=True)
def require_openai_api_key():
    if "OPENAI_API_KEY" not in os.environ:
        os.environ["OPENAI_API_KEY"] = "dummy"

@pytest.fixture
def conf():
    models_conf = ModelsConfig(linking="openai/gpt-oss-120b:nitro", sql_gen="openai/gpt-oss-120b:nitro")
    return ExperimentConfig(
        idx="test_idx",
        pipe="test_pipe",
        ds="test",
        models=models_conf,
        schema_options=50,
        x1="x1",
        x2="x2",
        x3="x3"
    )

