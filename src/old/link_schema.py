from typing import Dict

from loguru import logger


class LinkSchema(PromptProcessor):

    @staticmethod
    def extract_schema_links(row, output):
        schema_links = extract_object(output)
        print(schema_links)
        if schema_links is None:
            schema_links = dict()
            row['raw_schema_links'] = output
        elif isinstance(schema_links, str):
            schema_links = eval(schema_links)
        print(schema_links)
        question = row['question']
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

    def _process_output(self, row, output):
        return LinkSchema.extract_schema_links(row, output)

    def _get_prompt(self, row):
        question = row['question']
        schema_items = row['schema_items']
        value_list = row['values']
        return SCHEMA_LINK_PROMPT_V7.format(schema_items=schema_items, question=question, value_List=value_list)
        # candidate_links = row['sql_schema_items']
        # return SCHEMA_LINK_PROMPT_V7_TMP.format(schema_items=schema_items, question=question, value_List=value_list, candidate_links=candidate_links)

