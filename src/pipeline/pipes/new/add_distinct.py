from loguru import logger
from src.db.sqlite_facade import SqliteFacade
from sqlglot import exp, parse_one

from src.pipeline.pipes.experimental.fix_eq_literals import is_num
from src.pipeline.stage import PipelineStage, requires, provides, StateUpdate
from src.store.dp_repo import Datapoint


def add_distinct(sql):
    ast = parse_one(sql, read="sqlite")
    select = ast.find(exp.Select)
    for projection in select.expressions:
        expr = projection.this if isinstance(projection, exp.Alias) else projection

        if isinstance(expr, exp.AggFunc):
            expr.set("this", exp.Distinct(expressions=[expr.this]))
        else:
            select.set("distinct", exp.Distinct())

    sql = ast.sql(dialect="sqlite")
    return sql


@requires({'repair_sql'})
@provides({'distinct_sql'})
class AddDistinct(PipelineStage):
    def __init__(self, conf):
        super().__init__(conf)
        self.dbf = SqliteFacade(conf.database_dir)

    async def _process_internal_single(self, d: Datapoint) -> StateUpdate:
        sql = d.state.repair_sql
        try:
            sql_res, sql_err = self.dbf.execute_with_timeout(d.input.db_id, sql, 10)
            sql_res_unique = set(map(tuple, sql_res))
            if sql_res and len(sql_res) > len(sql_res_unique):
                sql = add_distinct(sql)
        except Exception as e:
            logger.warning(f"Failed to add distinct: {e}")
        updates = {
            'distinct_sql': sql
        }
        return updates
