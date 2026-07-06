from loguru import logger
from sqlglot import parse_one
from sqlglot.optimizer.qualify import qualify

from src.conf.expr_conf_tpl import ExperimentConfig
from src.db.parser import traverse_sql, iterate_scopes
from src.db.schema_repo import DatabaseSchema
from src.pipeline.stage import PipelineStage, StateUpdate, requires, provides
from src.store.dp_repo import Datapoint


def qualify_tables(sql, schema):
    try:
        ast = parse_one(sql, read="tsql")
        qualified_ast = qualify(ast, schema=schema, allow_partial_qualification=True)
        qualified_sql = qualified_ast.sql(dialect="tsql")
        return qualified_sql
    except Exception as e:
        logger.warning(f"Failed to qualify tables: {e}, \n sql={sql}")
        return sql


@requires({'local_sql', 'actual_to_symbol'})
@provides({'symbolic_local_sql'})
class AddSymbolicLocalSql(PipelineStage):
    def __init__(self, conf: ExperimentConfig):
        super().__init__(conf)

    async def _process_internal_single(self, d: Datapoint) -> StateUpdate:
        sql = d.state.local_sql
        db_id = d.input.db_id
        try:
            schema = DatabaseSchema.from_yaml(d.state.db_schema)
            full_sql = iterate_scopes(sql, schema)
            # symbolic_sql = full_sql
            # symbolic_sql = qualify_tables(sql, schema.to_sqlglot_schema())
            symbolic_sql = traverse_sql(full_sql, d.state.actual_to_symbol)
            return {'symbolic_local_sql': symbolic_sql}
        except Exception as e:
            logger.error(f"Failed to add symbolic local sql: {e}, \n sql={sql}, db_id={db_id}")
            return {'symbolic_local_sql': "SELECT 1"}
            # raise
