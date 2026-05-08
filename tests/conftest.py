import os

import pytest


@pytest.fixture(autouse=True)
def require_openai_api_key():
    if "OPENAI_API_KEY" not in os.environ:
        pytest.fail("OPENAI_API_KEY is not set")
