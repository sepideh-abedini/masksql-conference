from src.conf.expr_conf_tpl import ExperimentConfig
from src.pipeline.pipes.llm.prompt_stage import PromptStage
from src.pipeline.stage import requires, provides
from src.prompts.detect_values_prompt import DETECT_VALUES_PROMPT
from src.prompts.workshop.detect_values_prompt_workshop import DETECT_VALUES_PROMPT_WORKSHOP
from src.store.dp_repo import Datapoint
from src.utils.llm_util import extract_object


@requires({'schema_items'})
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
        return DETECT_VALUES_PROMPT_WORKSHOP.format(question=question, schema_items=schema_items)
