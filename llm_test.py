import asyncio

from src.utils.llm_util import send_prompt
from src.utils.log_utils import configure_logging

configure_logging()


async def main():
    prompt = "What is the capital of France?"
    print("Prompt:", prompt, "\n")
    for model in [
        "gpt-4.1-mini",
    #     # "gpt-4.1",
    #     # "gpt-4o-mini",
    #     # "gpt-5.4",
    #     # "gpt-5.4-nano",
    #     "gpt-5-mini",
    #     # "gpt-5-chat-latest",
    #     # "gpt-5.1-chat-latest",
    ]:
        try:
            model_id = f"openai/{model}"
            # model_id = "openai/gpt-5-chat"
            res = await send_prompt(prompt, model=model_id)
            print(f'{model}:', res)
        except Exception as e:
            print(f"Failed to send prompt to {model}")


if __name__ == '__main__':
    asyncio.run(main())
