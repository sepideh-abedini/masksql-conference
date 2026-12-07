import ast
import os
import re
from typing import Tuple, Optional

import json5
from loguru import logger
from openai import AsyncClient, APITimeoutError
from openai.types import CompletionUsage

VLM_ARCH = os.environ.get("VLM_ARCH")
TIMEOUT = int(os.environ.get("OPENAI_TIMEOUT", "60"))
MAX_COMPLETION_TOKENS = int(os.environ.get("MAX_COMPLETION_TOKENS"))

logger.info(f"MAX COMPLETION TOKENS: {MAX_COMPLETION_TOKENS}")

prompt_logger = logger.bind(type="prompt")

wrappers = {
    "mistral": lambda prompt: f"<s>[INST] {prompt} [/INST]",
    "gemma": lambda prompt: f"<bos><start_of_turn>user\n{prompt}<end_of_turn>\n<start_of_turn>model\n",
    "llama": lambda
        prompt: f"<|begin_of_text|><|start_header_id|>user<|end_header_id|>\n{prompt}\n<|eot_id|><|start_header_id|>assistant<|end_header_id|>"

}


def wrap_prompt(prompt):
    if VLM_ARCH in wrappers:
        print("Wrapping prompt for", VLM_ARCH)
        return wrappers[VLM_ARCH](prompt)
    return prompt


async def send_prompt(prompt, model=os.getenv("OPENAI_MODEL")) -> tuple[str, CompletionUsage | None]:
    if model == "vlm":
        prompt = wrap_prompt(prompt)
    client = AsyncClient(
        timeout=TIMEOUT,
    )
    try:
        response = await client.chat.completions.create(
            model=model,
            messages=[
                {
                    "role": "user",
                    "content": prompt,
                },
            ],
            max_completion_tokens=MAX_COMPLETION_TOKENS,
            timeout=TIMEOUT,
            # extra_body={"usage": {"include": True}, },
            temperature=0.0
        )
        content = response.choices[0].message.content
        # if response.choices[0].finish_reason == "stop":
        #     raise RuntimeError(f"Insufficient max tokens: {MAX_COMPLETION_TOKENS}")
        if content is None:
            raise RuntimeError(f"Content is none!")
    except APITimeoutError as e:
        logger.error(f"LM prompt timed out:{e}")
        if model == "vlm":
            return "", None
        raise e
    except Exception as e:
        logger.error(f"LM prompt failed:{e}\n{prompt}")
        raise e
    prompt_logger.info("#" * 100)
    prompt_logger.info(f"Prompt:\n{prompt}")
    prompt_logger.info("*" * 50)
    prompt_logger.info(f"Response:\n{content}")
    prompt_logger.info("#" * 100)
    prompt_logger.info(f"Prompt sent for {model}")
    return content, response.usage


def extract_json(text: str):
    try:
        if "```json" in text:
            res = re.findall(r"```json([\s\S]*?)```", text)
            text = res[0]
        elif "```" in text:
            res = re.findall(r"```([\s\S]*?)```", text)
            text = res[0]
        json_res = json5.loads(text)
        return json_res
    except Exception as e:
        logger.warning(f"Failed to extract json from: {text}, error={e}")
        return None


def eval_literal(text: str):
    try:
        if "```json" in text:
            res = re.findall(r"```json([\s\S]*?)```", text)
            text = res[0]
        elif "```" in text:
            res = re.findall(r"```(?:\w+)?\n([\s\S]*?)```", text)
            text = res[0]
        # elif "```" in text:
        #     res = re.findall(r"```([\s\S]*?)```", text)
        #     text = res[0]
        obj = ast.literal_eval(text)
        return obj
    except Exception as e:
        logger.warning(f"Failed eval literal: {text}, error={e}")
        return None


def extract_object(text: str):
    obj = extract_json(text)
    if obj is None:
        obj = eval_literal(text)
    if obj is None:
        logger.warning(f"Failed to extract object: {text}")
        obj = None
    return obj


def extract_sql(text: str) -> str:
    try:
        if "```sql" in text:
            res = re.findall(r"```sql([\s\S]*?)```", text, re.IGNORECASE)
            return res[0].strip()
        if "```" in text:
            res = re.findall(r"```([\s\S]*?)```", text)
            return res[0].strip()
        sql = text.strip()
        if sql.startswith("`") and sql.endswith("`"):
            sql = sql[1:-1]
        return sql
    except Exception as e:
        logger.warning(f"Failed to extract sql: {text}, error={e}")
        return text.strip()


def extract_int(text: str) -> Optional[int]:
    if match := re.search(r"\d+", text):
        number = int(match.group())
        return number
    return None
