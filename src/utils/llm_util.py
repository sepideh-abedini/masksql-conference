import ast
import os
import re
from typing import Tuple, Optional

import json5
from loguru import logger
from openai import AsyncClient
from openai.types import CompletionUsage

VLM_ARCH = os.environ.get("VLM_ARCH")
TIMEOUT = int(os.environ.get("OPENAI_TIMEOUT", "60"))
MAX_COMPLETION_TOKENS = int(os.environ.get("MAX_COMPLETION_TOKENS", "1000"))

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


async def send_prompt(prompt, model=os.getenv("OPENAI_MODEL")) -> Tuple[str, Optional[CompletionUsage], int]:
    if model == "vlm":
        prompt = wrap_prompt(prompt)
    client = AsyncClient(
        # organization=os.getenv("OPENAI_GROUP_ID"),
        # project=os.getenv("OPENAI_PROJ_ID"),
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
            extra_body={
                "usage": {"include": True},
                # "provider": {
                #     "only": ["openai"],
                #     "allow_fallbacks": False,
                # },
            },
            temperature=0.0
        )
        prompt_logger.debug("#" * 150)
        prompt_logger.debug(f"Prompt:\n{prompt}")
        prompt_logger.debug(f"Response:\n*****\n{response}\n*****\n")
        prompt_logger.debug("#" * 150)
    except Exception as e:
        logger.error(f"LM prompt failed:{e}\n{prompt}")
        return "", None, 0

    if response.choices is None:
        logger.error(f"LM prompt failed: {response.model_extra}")
        return "", None, 0
        # raise Exception(f"LM prompt failed: {response.model_extra}")
    usage = None
    if response.usage:
        usage = response.usage
    try:
        cost = response.usage.model_extra["cost_details"]["upstream_inference_cost"]
        if cost is None:
            cost = 0
    except Exception as e:
        logger.error(f"Failed to extract cost from response: {response.model_extra}")
        cost = 0
    content = response.choices[0].message.content
    logger.debug(f"Response:\n*****\n{content}\n*****\n")
    if content is None:
        logger.error(f"Content is none: {response}")
    return content, usage, cost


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
        logger.error(f"Failed to extract object: {text}")
        obj = None
    return obj
