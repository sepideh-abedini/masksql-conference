import re

from src.db.parser import iterate_scopes, traverse_sql
from src.db.schema_repo import DatabaseSchema
from src.db.sqlite_facade import SqliteFacade

from loguru import logger

from src.conf.expr_conf_tpl import ExperimentConfig
from src.pipeline.pipes.experimental.repair_sql_prompt_v7 import REPAIR_SQL_PROMPT_V7
from src.pipeline.pipes.llm.prompt_stage import PromptStage
from src.pipeline.stage import requires, provides, StateUpdate
from src.prompts.pick_sql_prompt import PICK_SQL_PROMPT_V1
from src.prompts.pick_sql_prompt_v2 import PICK_SQL_PROMPT_V2
from src.prompts.repair_sql_prompt import REPAIR_SQL_PROMPT_V6
from src.prompts.workshop.repair_sql_prompt_workshop import REPAIR_SQL_PROMPT_WORKSHOP
from src.store.dp_repo import Datapoint
from src.utils.llm_util import extract_sql


@requires({'db_schema', 'concrete_sql', 'pre_repair_err', 'pre_repair_res'})
@provides({'repair_sql'})
class RepairSQL(PromptStage):

    def __init__(self, conf: ExperimentConfig):
        super().__init__(conf, conf.models.repair)

    def _process_output(self, dp: Datapoint, output: str):
        row = dp.state
        sql = extract_sql(output)
        if sql == "SELECT":
            logger.warning(f"Failed to extract sql from: {output}")
            sql = row.concrete_sql
        return sql

    def _get_prompt(self, dp: Datapoint):
        row = dp.state
        question = dp.input.question
        schema = row.db_schema
        sql = row.concrete_sql
        err = row.pre_repair_err
        pred_res = row.pre_repair_res[:50] if row.pre_repair_res is not None else []
        exec_res = f"Execution Result: {pred_res}, Execution Error: {err}"
        prompt = REPAIR_SQL_PROMPT_WORKSHOP.format(question=question, schema=schema, sql=sql, exec_res=exec_res)
        return prompt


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


@requires({'local_sql', 'concrete_sql', 'repair_sql', 'distinct_sql'})
@provides({'pred_sql'})
class PickSql(PromptStage):
    def __init__(self, conf: ExperimentConfig):
        super().__init__(conf, conf.models.repair)
        self.dbf = SqliteFacade(conf.database_dir)
        self.state = dict()

    def _process_output(self, dp: Datapoint, output: str):
        row = dp.state
        sqls = self.state[dp.idx.serialize_to_string()]
        picked_idx = extract_num(output)
        if picked_idx is None:
            logger.warning(f"Failed to num from: {output}")
            return row.repair_sql
        picked_idx = int(picked_idx)
        if picked_idx >= len(sqls):
            logger.warning(f"Invalid pick idx: {picked_idx}")
            return row.repair_sql
        return sqls[picked_idx][0]

    def mask_sql(self, d: Datapoint, sql: str) -> str | None:
        try:
            schema = DatabaseSchema.from_yaml(d.state.db_schema)
            full_sql = iterate_scopes(sql, schema)
            symbolic_sql = traverse_sql(full_sql, d.state.actual_to_symbol)
            return symbolic_sql
        except Exception as e:
            logger.error(f"Failed to add symbolic local sql: {e}, \n sql={sql}")
            return None

    def _get_prompt(self, dp: Datapoint):
        row = dp.state
        question = dp.input.question
        schema = row.db_schema
        sqls = self.state[dp.idx.serialize_to_string()]
        sql_options = dict()
        sql_results = dict()
        for i, q in enumerate(sqls):
            sql_options[i] = q[0]
        for i, q in enumerate(sqls):
            sql_results[i] = q[1]

        prompt = PICK_SQL_PROMPT_V2.format(question=question, schema=schema,
                                           queries=sql_options,
                                           results=sql_results,
                                           options=sql_options.keys())
        return prompt

    async def _process_internal_single(self, d: Datapoint) -> StateUpdate:
        row = d.state
        db_id = d.input.db_id
        queries = [row.local_sql, row.concrete_sql, row.repair_sql, row.distinct_sql]

        valid_qs = []
        for q in queries:
            q_res, q_err = self.dbf.execute_with_timeout(db_id, q, 15)
            if q_err is None and q_res is not None and len(q_res) > 0:
                valid_qs.append((q, q_res[:25]))

        if len(valid_qs) == 1:
            logger.info(f"Only one valid query for {d.idx}")
            return {'pred_sql': valid_qs[0][0]}
        if len(valid_qs) == 0:
            logger.info(f"No valid query for {d.idx}")
            return {'pred_sql': row.repair_sql}

        self.state[d.idx.serialize_to_string()] = valid_qs

        logger.info(f"Picking from {len(valid_qs)} options for {d.idx}")
        return await super()._process_internal_single(d)
