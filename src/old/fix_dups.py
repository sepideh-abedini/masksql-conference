from loguru import logger

from src.prompts.fix_dups_prompt import FIX_DUPS_PROMPT
from src.utils.llm_util import extract_sql


class FixDuplicates():

    def _process_output(self, row, output):
        sql = extract_sql(output)
        if sql == "SELECT":
            logger.error(f"Failed to extract sql from: {output}")
            return row['pred_sql']
        row.setdefault('sql_versions', []).append(sql)
        return sql

    def _get_prompt(self, row):
        question = row['question']
        # schema = row['schema']
        schema = row['orig_schema']
        sql = row['pred_sql']
        err = row['eval']['pred_err']
        pred_res = row['eval']['pred']
        exec_res = f"Execution Result: {pred_res}, Execution Error: {err}"
        # prompt = REPAIR_SQL_PROMPT_V3.format(question=question, schema=schema, sql=sql, exec_res=exec_res)
        prompt = FIX_DUPS_PROMPT.format(question=question, schema=schema, sql=sql, exec_res=exec_res,
                                        dup_results=row.get('dup_results', False))
        return prompt

    async def _process_row(self, row):
        pred_res = row['eval']['pred']
        if pred_res is not None:
            pred_res_set = set(map(lambda x: tuple(x), pred_res))
            if len(pred_res_set) != len(pred_res):
                logger.info(f"Duplicate rows detected: {row['idx']}")
                row['dup_results'] = True
                return await super()._process_row(row)
        return row
