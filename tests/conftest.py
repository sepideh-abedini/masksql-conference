import asyncio
import os
import random

import numpy as np
import pytest
from tqdm.asyncio import tqdm_asyncio

from src.env import env

TEST_ENV = {
    "max_conc": 1,
    "datapoint_db": 15,
    "max_completion_tokens": 5000,
    "openai_base_url": "https://openrouter.ai/api/v1",
    "exports_dir": "tmp/test-exports",
    "prompt_logs": False,
}

if os.environ.get("PYTHONHASHSEED") != "0":
    pytest.exit("Run tests with PYTHONHASHSEED=0 so prompts match the recorded cassettes", returncode=4)

for key, value in TEST_ENV.items():
    setattr(env, key, value)
env.select(limit=2, start=None, force=True)
if not env.openai_api_key:
    env.openai_api_key = "replay"


async def ordered_gather(*tasks, **kwargs):
    return await asyncio.gather(*tasks)


@pytest.fixture(scope="session")
def vcr_config():
    return {
        "match_on": ["method", "uri", "body"],
        "filter_headers": ["authorization"],
        "ignore_hosts": ["huggingface.co"],
        "decode_compressed_response": True,
        "allow_playback_repeats": True,
    }


@pytest.fixture
def default_cassette_name():
    return "full_pipe"


@pytest.fixture(scope="session", autouse=True)
def loaded_pipe():
    from src.pipeline.pipe_factory import PipelineFactory

    factory = PipelineFactory()
    factory.get_stages("full")


@pytest.fixture(autouse=True)
def ordered_tasks(monkeypatch):
    monkeypatch.setattr(tqdm_asyncio, "gather", ordered_gather)


@pytest.fixture(autouse=True)
def fresh_state():
    from src.store.dp_repo_new import DatapointRepositoryNew

    repo = DatapointRepositoryNew()
    repo.flush()
    random.seed(0)
    np.random.seed(0)
