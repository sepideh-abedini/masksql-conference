from src.conf.expr_conf_tpl import ExperimentConfig
from src.pipeline.pipes.llm.prompt_stage import PromptStage
from src.pipeline.stage import requires, provides
from src.prompts.detect_values_prompt import DETECT_VALUES_PROMPT
from src.prompts.workshop.detect_values_prompt_workshop import DETECT_VALUES_PROMPT_WORKSHOP
from src.prompts.workshop.detect_values_prompt_workshop_value_samples import DETECT_VALUES_PROMPT_WORKSHOP_VALUE_SAMPLES
from src.store.dp_repo import Datapoint
from src.utils.llm_util import extract_object


@requires({'schema_items'})
# @requires({'db_schema_value_samples'})
@provides({'values'})
class DetectValues(PromptStage):
    def __init__(self, conf: ExperimentConfig):
        super().__init__(conf, conf.models.linking)

    def _process_output(self, dp: Datapoint, output: str):
        obj = extract_object(output)
        if obj is None:
            obj = []
        elif isinstance(obj, str):
            obj = eval(obj)
        refined = []
        for item in obj:
            if not isinstance(item, str):
                item = str(item)
            refined.append(item)
        return refined

    def _get_prompt(self, dp: Datapoint) -> str:
        schema_items = dp.state.schema_items
        question = dp.input.question
        db_schema_value_samples = dp.state.db_schema_value_samples
        return DETECT_VALUES_PROMPT_WORKSHOP.format(question=question, schema_items=schema_items)
        # return DETECT_VALUES_PROMPT_WORKSHOP_VALUE_SAMPLES.format(question=question,
        #                                                           schema_value_samples=db_schema_value_samples)
