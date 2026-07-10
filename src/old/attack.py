from loguru import logger

from src.conf.expr_conf_tpl import ExperimentConfig
from src.pipeline.pipes.llm.prompt_stage import PromptStage
from src.prompts.token_inference_attack_prompt import TOKEN_INFERENCE_ATTACK_PROMPT
from src.store.dp_repo import Datapoint
from src.utils.llm_util import extract_json


class AddInferenceAttackDict(PromptStage):
    def __init__(self, conf: ExperimentConfig):
        super().__init__(conf, "attack_dict", conf.models.linking)

    def _process_output(self, dp: Datapoint, output: str):
        result = extract_json(output)
        if result is None:
            # raise PromptProcessorException("Invalid output", output)
            logger.error(f"Invalid output for attack: {output}")
            return {}
        # masked_terms = row['symbolic']['masked_terms'] # row is not available here easily without passing it or getting it from somewhere else if needed for validation

        # for symbol in masked_terms.values():
        #     if symbol not in result:
        #         if "*" not in symbol:
        #             logger.warning(f"Symbol not found: {symbol}")
        return result

    def _get_prompt(self, dp: Datapoint) -> str:
        row = dp.state
        symbolic_question = row['symbolic']['question']
        symbolic_schema = row['symbolic']['schema']
        masked_terms = row['symbolic']['masked_terms']
        output_template = dict()
        for term, symbol in masked_terms.items():
            output_template[symbol] = "?"

        return TOKEN_INFERENCE_ATTACK_PROMPT.format(question=symbolic_question, schema=symbolic_schema,
                                                    output_template=output_template)
