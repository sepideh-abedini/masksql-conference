from src.conf.expr_conf_tpl import ExperimentConfig
from src.pipeline.pipes.llm.prompt_stage import PromptStage
from src.prompts.value_link_prompt import VALUE_LINKING_PROMPT
from src.store.dp_repo import Datapoint
from src.utils.llm_util import extract_object


class LinkValues(PromptStage):
    def __init__(self, conf: ExperimentConfig):
        super().__init__(conf, "value_links", conf.models.linking)

    def _process_output(self, dp: Datapoint, output: str):
        obj = extract_object(output)
        if obj is None:
            return dict()
        elif isinstance(obj, str):
            obj = eval(obj)
        return obj

    def _get_prompt(self, dp: Datapoint) -> str:
        row = dp.state
        schema_items = row.get('schema_items', [])
        question = dp.input['question']
        values = row.get('values', [])
        columns = list(filter(lambda x: "." in x, map(lambda x: x.split(":")[1], schema_items)))
        return VALUE_LINKING_PROMPT.format(question=question, values=values, columns=columns)
