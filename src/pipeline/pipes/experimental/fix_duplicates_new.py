from loguru import logger

from src.conf.expr_conf_tpl import ExperimentConfig
from src.pipeline.pipes.llm.prompt_stage import PromptStage
from src.pipeline.stage import requires, provides, StateUpdate
from src.prompts.fix_dups_prompt import FIX_DUPS_PROMPT
from src.store.dp_repo import Datapoint
from src.utils.llm_util import extract_sql


@requires({'db_schema', 'pred_sql'})
@provides({'dup_fixed'})
class FixDuplicates(PromptStage):
    def __init__(self, conf: ExperimentConfig):
        super().__init__(conf, conf.models.linking)

    def _process_output(self, dp: Datapoint, output: str):
        sql = extract_sql(output)
        return sql

    def _get_prompt(self, dp: Datapoint) -> str:
        question = dp.input.question
        row = dp.state
        # schema = row['schema']
        schema = row.db_schema
        sql = row.pred_sql
        err = row.pred_err
        pred_res = row.pred_res[:50]
        exec_res = f"Execution Result: {pred_res}, Execution Error: {err}"
        prompt = FIX_DUPS_PROMPT.format(question=question, schema=schema, sql=sql, exec_res=exec_res)
        return prompt

    async def _process_internal_single(self, d: Datapoint) -> StateUpdate:
        pred_res = d.state.pred_res
        if pred_res is not None:
            pred_res_set = set(map(lambda x: tuple(x), pred_res))
            if len(pred_res_set) != len(pred_res) or len(pred_res) == 1:
                logger.info(f"Duplicate rows suspect!: {d.idx}")
                return await super()._process_internal_single(d)
        return {'pred_sql': d.state.pred_sql}
