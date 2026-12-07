from typing import Dict

from loguru import logger

from src.conf.expr_conf_tpl import ExperimentConfig
from src.pipeline.pipes.llm.prompt_stage import PromptStage
from src.pipeline.pipes.schema.schema_link_prompt import SCHEMA_LINK_PROMPT_V7
from src.pipeline.stage import requires, provides
from src.store.dp_repo_new import Datapoint
from src.utils.llm_util import extract_object


@requires({'schema_items', "values"})
@provides({'schema_links'})
class LinkSchema(PromptStage):

    def __init__(self, conf: ExperimentConfig):
        super().__init__(conf, conf.models.schema_linking)

    @staticmethod
    def extract_schema_links(dp: Datapoint, output: str):
        schema_links = extract_object(output)
        raw_schema_links = output
        if isinstance(schema_links, str):
            schema_links = eval(schema_links)
        question = dp.input.question
        schema_items = dp.state.schema_items
        refined_links = dict()
        if schema_links is None or (isinstance(schema_links, list)
                or isinstance(schema_links, set)
                or isinstance(schema_links, str)
                or isinstance(schema_links, tuple)):
            logger.warning(f"Invalid schema links: {schema_links}")
            schema_links = dict()

        for question_term, schema_item in schema_links.items():
            if question_term.lower() not in question.lower():
                logger.warning(
                    f"Invalid schema link {question_term} -> {schema_item}, term not found in question.\n\tQuestion: {question}")
                continue
            if isinstance(schema_item, list):
                for si in schema_item:
                    if si.lower() not in [i.lower() for i in schema_items]:
                        logger.warning(
                            f"Invalid schema link {question_term} -> {si}, schema item not exists:\n\tSchema Items: {schema_items}")
                        continue
            else:
                if not schema_item or schema_item.lower() not in [i.lower() for i in schema_items]:
                    logger.warning(
                        f"Invalid schema link {question_term} -> {schema_item}, schema item not exists.\n\tSchema Items: {schema_items}")
                    continue
            refined_links[question_term] = schema_item
        return refined_links

    def _process_output(self, row, output):
        return LinkSchema.extract_schema_links(row, output)

    def _get_prompt(self, dp: Datapoint):
        question = dp.input.question
        schema_items = dp.state.schema_items
        value_list = dp.state.values
        return SCHEMA_LINK_PROMPT_V7.format(schema_items=schema_items, question=question, value_List=value_list)
        # candidate_links = row['sql_schema_items']
        # return SCHEMA_LINK_PROMPT_V7_TMP.format(schema_items=schema_items, question=question, value_List=value_list, candidate_links=candidate_links)
