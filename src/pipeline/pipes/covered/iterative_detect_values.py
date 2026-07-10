from src.conf.expr_conf_tpl import ExperimentConfig
from loguru import logger
from src.pipeline.pipes.llm.iterative_prompt_stage import IterativePromptStage
from src.pipeline.pipes.llm.prompt_stage import PromptStage
from src.pipeline.stage import requires, provides
from src.prompts.detect_values_prompt import DETECT_VALUES_PROMPT
from src.prompts.workshop.detect_values_prompt_workshop import DETECT_VALUES_PROMPT_WORKSHOP
from src.prompts.workshop.detect_values_prompt_workshop_iterative import DETECT_VALUES_PROMPT_WORKSHOP_ITERATIVE
from src.prompts.workshop.detect_values_prompt_workshop_value_samples import DETECT_VALUES_PROMPT_WORKSHOP_VALUE_SAMPLES
from src.store.dp_repo import Datapoint
from src.utils.llm_util import extract_object
from src.utils.utils import replace_str_punc, replace_str_punc_once, find_str_punc

MASK_TOKEN = "###"


# @requires({'schema_items'})
@provides({'values'})
class DetectValuesIterative(IterativePromptStage):
    def __init__(self, conf: ExperimentConfig):
        super().__init__(conf, conf.models.linking, 3)

    def _get_prompt_next_itr(self, dp: Datapoint, res_list: list, i: int) -> str:
        question = dp.input.question
        for item in res_list:
            if item.lower() in question.lower():
                question = replace_str_punc_once(question, item, MASK_TOKEN)
        logger.info(f"Question after replacing [{i}]: {question}")
        return DETECT_VALUES_PROMPT_WORKSHOP_ITERATIVE.format(question=question)

    def _process_output(self, dp: Datapoint, output: str):
        output = output.strip().strip("\"'")
        return output

    def _process_res_list(self, dp: Datapoint, res_list: list) -> list:
        refined_list = []
        for item in res_list:
            if MASK_TOKEN in item:
                continue
            if find_str_punc(dp.input.question, item):
                refined_list.append(item)
        return refined_list
