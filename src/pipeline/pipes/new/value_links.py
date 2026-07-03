from src.conf.expr_conf_tpl import ExperimentConfig
from src.pipeline.pipes.llm.prompt_stage import PromptStage
from src.pipeline.stage import requires, provides
from src.prompts.value_link_prompt import VALUE_LINKING_PROMPT
from src.prompts.workshop.link_values_prompt_workshop import VALUE_LINKING_PROMPT_WORKSHOP
from src.store.dp_repo import Datapoint
from src.utils.llm_util import extract_object


@requires({'schema_items', "values"})
@provides({'value_links'})
class LinkValues(PromptStage):
    def __init__(self, conf: ExperimentConfig):
        super().__init__(conf, conf.models.linking)

    def _process_output(self, dp: Datapoint, output: str):
        obj = extract_object(output)
        if obj is None:
            return dict()
        elif isinstance(obj, str):
            obj = eval(obj)
        return obj

    def _get_prompt(self, dp: Datapoint) -> str:
        row = dp.state
        schema_items = row.schema_items
        question = dp.input.question
        values = row.values
        columns = list(filter(lambda x: "." in x, map(lambda x: x.split(":")[1], schema_items)))
        return VALUE_LINKING_PROMPT_WORKSHOP.format(question=question, values=values, columns=columns)
