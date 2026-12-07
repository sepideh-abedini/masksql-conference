import asyncio
import os
import random

import numpy as np
import pytest
from tqdm.asyncio import tqdm_asyncio

from src.commands.env import Env

TEST_ENV = {
    "MAX_CONC": "1",
    "DATAPOINT_DB": "15",
    "MAX_COMPLETION_TOKENS": "5000",
    "OPENAI_BASE_URL": "https://openrouter.ai/api/v1",
    "EXPORTS_DIR": "tmp/test-exports",
    "PROMPT_LOGS": "0",
}

if os.environ.get("PYTHONHASHSEED") != "0":
    pytest.exit("Run tests with PYTHONHASHSEED=0 so prompts match the recorded cassettes", returncode=4)

os.environ.update(TEST_ENV)
Env.load(limit=2, start=None, force=True)
os.environ.setdefault("OPENAI_API_KEY", "replay")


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
    client = Env.redis()
    client.flushdb()
    random.seed(0)
    np.random.seed(0)
