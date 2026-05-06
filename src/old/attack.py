from loguru import logger

from src.pipe.attack_prompts.attack_raw_v1 import ATTACK_PROMPT_RAW_V1
from src.pipe.attack_prompts.attack_v4 import ATTACK_PROMPT_V4
from src.pipe.attack_prompts.reid_attack_text_v1 import REID_ATTACK_TEXT_V1
from src.pipe.detect_values_prompts.prompt_processor import PromptProcessor
from src.pipe.detect_values_prompts.retry_prompt_processor import RetryPromptProcessor, PromptProcessorException
from src.pipe.llm_util import extract_json


class AddInferenceAttackDict(RetryPromptProcessor):

    def _get_prompt_no_extra(self, row):
        symbolic_question = row['symbolic']['question']
        symbolic_schema = row['symbolic']['schema']
        masked_terms = row['symbolic']['masked_terms']
        output_template = dict()
        for term, symbol in masked_terms.items():
            output_template[symbol] = "?"

        return ATTACK_PROMPT_V4.format(question=symbolic_question, schema=symbolic_schema,
                                       output_template=output_template)

    def _process_output(self, row, output):
        result = extract_json(output)
        if result is None:
            raise PromptProcessorException("Invalid output", output)
        masked_terms = row['symbolic']['masked_terms']

        for symbol in masked_terms.values():
            if symbol not in result:
                if "*" not in symbol:
                    logger.warning(f"Symbol not found: {symbol}")
                    # raise PromptProcessorException(f"Missing symbol {symbol}", output)
        return result

