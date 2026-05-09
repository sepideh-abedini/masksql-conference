import os

import pytest

from src.conf.expr_conf_tpl import ModelsConfig, ExperimentConfig


@pytest.fixture(autouse=True)
def require_openai_api_key():
    if "OPENAI_API_KEY" not in os.environ:
        raise Exception("OPENAI_API_KEY not set")

@pytest.fixture
def conf():
    # models_conf = ModelsConfig(linking="anthropic/claude-opus-4.7", sql_gen="openai/gpt-oss-120b:nitro")
    # models_conf = ModelsConfig(linking="qwen/qwen3-32b:nitro", sql_gen="openai/gpt-oss-120b:nitro")
    models_conf = ModelsConfig(linking="anthropic/claude-haiku-4.5", sql_gen="openai/gpt-oss-120b:nitro")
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

