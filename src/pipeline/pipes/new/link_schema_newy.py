from src.conf.expr_conf_tpl import ExperimentConfig
from src.pipeline.pipes.llm.prompt_stage import PromptStage
from src.pipeline.stage import requires, provides, PipelineExecException
from src.prompts.schema_link_prompt import SCHEMA_LINK_PROMPT
from src.prompts.workshop.schema_link_prompt_workshop import SCHEMA_LINK_PROMPT_WORKSHOP
from src.store.dp_repo import Datapoint
from src.utils.llm_util import extract_object
from loguru import logger
from rapidfuzz import process, fuzz


def find_most_similar(query, items):
    match, score, _ = process.extractOne(
        query,
        items,
        scorer=fuzz.ratio
    )
    return match, score


@requires({'schema_items', 'values'})
@provides({'schema_links'})
class LinkSchemaNew(PromptStage):
    def __init__(self, conf: ExperimentConfig):
        super().__init__(conf, conf.models.linking)

    def _process_output(self, dp: Datapoint, output: str):
        row = dp.state
        schema_links = extract_object(output)
        question = dp.input.question
        schema_items = row.schema_items
        refined_links = dict()

        for question_term, schema_item in schema_links.items():
            if question_term.lower() not in question.lower():
                logger.info(
                    f"Invalid schema link {question_term} -> {schema_item}, term not found in question: {question}, skipping!")
            if isinstance(schema_item, list):
                for si in schema_item:
                    if si.lower() not in [i.lower() for i in schema_items]:
                        raise PipelineExecException(
                            f"Invalid schema link {question_term} -> {si}, schema item not exists")
            else:
                if not schema_item or schema_item.lower() not in [i.lower() for i in schema_items]:
                    match, score = find_most_similar(schema_item.lower(), [i.lower() for i in schema_items])
                    logger.error(
                        f"Invalid schema link {question_term} -> {schema_item}, schema item not exists: most similar: {match} - {score}")
                    continue
                    # raise PipelineExecException(f"Invalid schema link {question_term} -> {schema_item}, schema item not exists: most similar: {match} - {score}")
            refined_links[question_term] = schema_item
        return refined_links

    def _get_prompt(self, dp: Datapoint) -> str:
        question = dp.input.question
        schema_items = dp.state.schema_items
        value_list = dp.state.values
        return SCHEMA_LINK_PROMPT_WORKSHOP.format(schema_items=schema_items, question=question, value_List=value_list)
