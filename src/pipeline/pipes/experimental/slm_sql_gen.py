from src.conf.expr_conf_tpl import ExperimentConfig
from src.pipeline.pipes.experimental.local_sql_gen_prompt import LOCAL_SQL_GEN_PROMPT
from src.pipeline.pipes.llm.prompt_stage import PromptStage
from src.pipeline.stage import requires, provides

from src.store.dp_repo import Datapoint
from src.utils.llm_util import extract_sql


@requires({'db_schema', 'schema_links', 'value_links'})
@provides({'local_sql'})
class SlmSqlGen(PromptStage):
    def __init__(self, conf: ExperimentConfig):
        super().__init__(conf, conf.models.linking)

    def _process_output(self, dp: Datapoint, output: str):
        sql = extract_sql(output)
        if sql is None:
            raise RuntimeError(f"Failed to extract sql from: {output}")
        return sql

    def _get_prompt(self, dp: Datapoint) -> str:
        row = dp.state
        question = dp.input.question
        schema = row.db_schema
        value_links = row.value_links
        schema_links = row.schema_links
        return LOCAL_SQL_GEN_PROMPT.format(question=question, schema=schema, value_links=value_links,
                                           schema_links=schema_links)
