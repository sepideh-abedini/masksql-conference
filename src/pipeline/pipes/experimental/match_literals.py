from loguru import logger
from sqlglot import exp
from sqlglot import parse_one

from src.pipeline.pipes.experimental.fix_literals import find_str_exact
from src.pipeline.stage import PipelineStage, requires, provides, StateUpdate
from src.store.dp_repo import Datapoint


@requires({'repair_sql', 'db_schema'})
@provides({'repair_sql'})
class MatchLiteralsWithQuestion(PipelineStage):
    async def _process_internal_single(self, d: Datapoint) -> StateUpdate:
        row = d.state
        sql = row.repair_sql
        try:
            question = d.input.question
            evidence = d.input.evidence
            ast = parse_one(sql, read="tsql")
            literals = [node for node in ast.find_all(exp.Literal)]
            for l in literals:
                match = find_str_exact(evidence, l.this)
                if match is None:
                    match = find_str_exact(question, l.this)
                if match is not None and match != l.this:
                    l.set('this', match)
            sql = ast.sql(dialect="sqlite")
        except Exception as e:
            logger.debug(f"Failed to match literals: {e}")
        return {"repair_sql": sql}
