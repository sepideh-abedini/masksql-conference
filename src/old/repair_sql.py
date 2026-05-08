import re

from loguru import logger

from src.conf.expr_conf_tpl import ExperimentConfig
from src.pipeline.pipes.llm.prompt_stage import PromptStage
from src.prompts.pick_sql_prompt import PICK_SQL_PROMPT_V1
from src.prompts.repair_sql_prompt import REPAIR_SQL_PROMPT_V6
from src.store.dp_repo import Datapoint
from src.utils.llm_util import extract_sql


class RepairSQL(PromptStage):

    def __init__(self, conf: ExperimentConfig):
        super().__init__(conf, "pred_sql", conf.models.repair)

    def _process_output(self, dp: Datapoint, output: str):
        row = dp.state
        sql = extract_sql(output)
        if sql == "SELECT":
            logger.error(f"Failed to extract sql from: {output}")
            return row['concrete_sql']
        row.setdefault('sql_versions', []).append(sql)
        return sql

    def _get_prompt(self, dp: Datapoint):
        row = dp.state
        question = row['question']
        # schema = row['schema']
        schema = row['orig_schema']
        sql = row['concrete_sql']
        err = row['pre_eval']['err']
        pred_res = row['pre_eval']['pred_res']
        exec_res = f"Execution Result: {pred_res}, Execution Error: {err}"
        # prompt = REPAIR_SQL_PROMPT_V3.format(question=question, schema=schema, sql=sql, exec_res=exec_res)
        prompt = REPAIR_SQL_PROMPT_V6.format(question=question, schema=schema, sql=sql, exec_res=exec_res)
        # prompt = REPAIR_SQL_PROMPT_V7.format(question=question, schema=schema, sql=sql, exec_res=exec_res)
        return prompt

    # async def _process_row(self, row):
    # if row['pre_eval']['acc'] == 1:
    #     row['pred_sql'] = row['concrete_sql']
    #     return row
    # else:
    #     return await super()._process_row(row)



def is_result_empty(result) -> bool:
    if result is None:
        return True
    if isinstance(result, (list, tuple)) and len(result) == 0:
        return True
    if isinstance(result, (list, tuple)) and len(result) == 1:
        first = result[0]
        if first in (None, [], (), [None], (None,), [0], (0,)):
            return True
    return False


def extract_num(text):
    match = re.search(r"\b\d+\b", text)
    if match:
        value = int(match.group())
        return value
    return None


class PickSql(PromptStage):

    def __init__(self, conf: ExperimentConfig):
        super().__init__(conf, "pred_sql", conf.models.pick)

    def _process_output(self, dp: Datapoint, output: str):
        row = dp.state
        picked_idx = extract_num(output)
        if picked_idx is None:
            logger.error(f"Failed to num from: {output}")
            return row['pred_sql']
        picked_idx = int(picked_idx)
        logger.info(f"PICKed: {picked_idx}")
        sqls = row['sql_versions']
        if picked_idx >= len(sqls):
            logger.error(f"Invalid pick idx: {picked_idx}")
            return row['pred_sql']
        return sqls[picked_idx]

    async def _process_internal(self, dp: Datapoint):
        row = dp.state
        eval_ = row['eval']
        err = eval_['pred_err']
        pred_res = eval_['pred']
        if err is not None or is_result_empty(pred_res):
            logger.info(f"Picking for idx: {row['idx']}")
            return await super()._process_internal(dp)
        return {}

    def _get_prompt(self, dp: Datapoint):
        row = dp.state
        question = row['question']
        # schema = row['schema']
        schema = row['orig_schema']
        sqls = row['sql_versions']
        queries = dict()
        for i, q in enumerate(sqls):
            queries[i] = q
        prompt = PICK_SQL_PROMPT_V1.format(question=question, schema=schema, queries=queries, options=queries.keys())
        # print("\n\n\nPICK PROMPT\n")
        # print(prompt)
        # print("\n\n\nPICK PROMPT\n")
        return prompt
