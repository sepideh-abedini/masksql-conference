import pytest

from src.utils.llm_util import send_prompt


@pytest.mark.asyncio
async def test_llm_call():
    model = "openai/gpt-oss-120b:nitro"
    prompt = "What is the capital of France?"
    res = await send_prompt(prompt, model=model)
    assert "paris" in res.lower()
    print("LLM output: ", res)
