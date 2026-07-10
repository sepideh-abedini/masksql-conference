from src.conf.expr_conf_tpl import ExperimentConfig
from src.pipeline.pipes.llm.iterative_prompt_stage import IterativePromptStage
from src.pipeline.stage import requires, provides
from src.prompts.workshop.schema_link_prompt_workshop_iterative import SCHEMA_LINK_PROMPT_ITERATIVE
from src.store.dp_repo import Datapoint
from src.utils.utils import replace_str_punc_once, find_str_punc
from loguru import logger

MASK_TOKEN = "$$$"


# @requires({'schema_items', 'values'})
@provides({'schema_links'})
class LinkSchemaIterative(IterativePromptStage):
    def __init__(self, conf: ExperimentConfig):
        super().__init__(conf, conf.models.linking, 5)

    def _process_output(self, dp: Datapoint, output: str):
        question = dp.input.question
        schema_items = dp.state.schema_items
        output = output.strip().strip("\"'")
        if "#" not in output:
            return None
        parts = output.split("#")
        term = parts[0].strip()
        if not find_str_punc(question, term):
            return None
        schema_item = parts[1].strip()
        if schema_item not in schema_items:
            return None
        return term, schema_item

    def _process_res_list(self, dp: Datapoint, res_list: list) -> dict:
        masked_question = self.mask_question(dp.input.question, res_list)
        logger.info(f"########################################## FINAL")
        logger.info(f"Schema links: {res_list}")
        logger.info(f"Question: {dp.input.question}")
        logger.info(f"Masked: {masked_question}")
        refined_list = []
        schema_links = dict()
        for term, schema_item in res_list:
            schema_links[term] = schema_item
        return schema_links

    def mask_question(self, question: str, res_list) -> str:
        for term, schema_item in res_list:
            if find_str_punc(question, term):
                question = replace_str_punc_once(question, term, MASK_TOKEN)
        return question

    def _get_prompt_next_itr(self, dp: Datapoint, res_list: list, i: int) -> str:
        question = dp.input.question
        schema_items = dp.state.schema_items
        question = self.mask_question(question, res_list)
        logger.info(f"Question after replacing [{i}]: {question}")
        return SCHEMA_LINK_PROMPT_ITERATIVE.format(schema_items=schema_items, question=question)
