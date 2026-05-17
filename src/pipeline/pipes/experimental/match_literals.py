from loguru import logger
from sqlglot import exp
from sqlglot import parse_one

from src.pipeline.stage import PipelineStage, requires, provides, StateUpdate
from src.store.dp_repo import Datapoint
from src.utils.str_utils import find_str


@requires({'pred_sql', 'db_schema'})
@provides({'pred_sql'})
class MatchLiteralsWithQuestion(PipelineStage):
    async def _process_internal(self, d: Datapoint) -> StateUpdate:
        row = d.state
        sql = row.pred_sql
        try:
            question = d.input.question
            evidence = d.input.evidence
            ast = parse_one(sql, read="tsql")
            literals = [node for node in ast.find_all(exp.Literal)]
            for l in literals:
                match = find_str(evidence, l.this)
                if match is None:
                    match = find_str(question, l.this)
                if match is not None and match != l.this:
                    l.set('this', match)
            sql = ast.sql(dialect="sqlite")
        except Exception as e:
            logger.debug(f"Failed to match literals: {e}")
        return {"pred_sql": sql}
