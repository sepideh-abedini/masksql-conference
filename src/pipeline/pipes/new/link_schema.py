from src.conf.expr_conf_tpl import ExperimentConfig
from src.pipeline.pipes.llm.prompt_stage import PromptStage
from src.prompts.schema_link_prompt import SCHEMA_LINK_PROMPT
from src.store.dp_repo import Datapoint
from src.utils.llm_util import extract_object
from loguru import logger


class LinkSchema(PromptStage):
    def __init__(self, conf: ExperimentConfig):
        super().__init__(conf, "schema_links", conf.models.linking)

    def _process_output(self, dp: Datapoint, output: str):
        row = dp.state
        schema_links = extract_object(output)
        if schema_links is None:
            schema_links = dict()
            row['raw_schema_links'] = output
        elif isinstance(schema_links, str):
            schema_links = eval(schema_links)
        question = dp.input['question']
        schema_items = row['schema_items']
        refined_links = dict()
        if (isinstance(schema_links, list)
                or isinstance(schema_links, set)
                or isinstance(schema_links, str)
                or isinstance(schema_links, tuple)):
            logger.error(f"Invalid schema links: {schema_links}")
            row['raw_schema_links'] = output
            schema_links = dict()

        for question_term, schema_item in schema_links.items():
            if question_term.lower() not in question.lower():
                logger.error(f"Invalid schema link {question_term} -> {schema_item}, term not found in question")
                continue
            if isinstance(schema_item, list):
                for si in schema_item:
                    if si.lower() not in [i.lower() for i in schema_items]:
                        logger.error(f"Invalid schema link {question_term} -> {si}, schema item not exists")
                        continue
            else:
                if not schema_item or schema_item.lower() not in [i.lower() for i in schema_items]:
                    logger.error(f"Invalid schema link {question_term} -> {schema_item}, schema item not exists")
                    continue
            refined_links[question_term] = schema_item
        return refined_links

    def _get_prompt(self, dp: Datapoint) -> str:
        question = dp.input['question']
        schema_items = dp.state['schema_items']
        value_list = dp.state.get('values', [])
        return SCHEMA_LINK_PROMPT.format(schema_items=schema_items, question=question, value_List=value_list)
