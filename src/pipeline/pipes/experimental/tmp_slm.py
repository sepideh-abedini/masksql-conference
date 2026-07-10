from sqlglot import parse_one

from src.conf.expr_conf_tpl import ExperimentConfig
from src.db.find_rel_col import extract_alias_map
from src.pipeline.pipes.experimental.local_sql_gen_prompt import LOCAL_SQL_GEN_PROMPT
from loguru import logger
from src.pipeline.pipes.experimental.tmp_slm_prompt import TMP_SLM_PROMPT
from src.pipeline.pipes.llm.prompt_stage import PromptStage
from src.pipeline.stage import requires, provides

from src.store.dp_repo import Datapoint
from src.utils.llm_util import extract_sql
from sqlglot import exp


def extract_missing_tables(sql):
    ast = parse_one(sql, dialect="tsql")
    alias_map = extract_alias_map(sql)
    columns = list(ast.find_all(exp.Column))
    col_tables = set()
    orig_tables = set(alias_map.values())
    for col in columns:
        table = col.table
        if col.table:
            if table in alias_map:
                table = alias_map[table]
            col_tables.add(table)
    missing_tables = col_tables.difference(orig_tables)
    return missing_tables


@requires({'db_schema', 'schema_links', 'value_links'})
@provides({'local_sql'})
class TmpSlm(PromptStage):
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
        sql = dp.state.concrete_sql
        err = row.pre_repair_err
        pred_res = row.pre_repair_res[:50] if row.pre_repair_res is not None else []
        exec_res = f"Execution Result: {pred_res}, Execution Error: {err}"
        try:
            missing_tables = extract_missing_tables(sql)
        except Exception as e:
            logger.error(f"Failed to extract missing tables: {e}")
            missing_tables = {}
        return TMP_SLM_PROMPT.format(question=question, schema=schema, sql=sql, exec_res=exec_res,
                                     missing_tables=missing_tables)
