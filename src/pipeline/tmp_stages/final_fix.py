import re
from typing import Dict, Any

from src.pipeline.stage import PipelineStage, provides, requires
from src.store.dp_repo_new import Datapoint


def fix_unmatched_double_quotes(d: Datapoint, sql: str) -> str:
    result = []
    in_quote = False
    token = []

    for ch in sql:
        if ch == '"':
            if in_quote:
                token.append(ch)
                result.append(''.join(token))
                token = []
                in_quote = False
            else:
                if token:
                    result.append(''.join(token))
                    token = []
                token.append(ch)
                in_quote = True
        else:
            token.append(ch)

    if token:
        if in_quote:
            token.append('"')
        result.append(''.join(token))

    return ''.join(result)


def fix_backtick_columns(d: Datapoint, sql: str) -> str:
    return re.sub(r'`([^`.]+)\.([^`.]+)`', r'`\1`.`\2`', sql)


def fix_trailing_distinct(d: Datapoint, sql: str) -> str:
    # Check if DISTINCT is the last word (possibly followed by whitespace or semicolon)
    if re.search(r'\bDISTINCT\s*;?\s*$', sql, re.IGNORECASE):
        # Remove trailing DISTINCT
        sql = re.sub(r'\bDISTINCT\s*;?\s*$', '', sql, flags=re.IGNORECASE)
        # Insert DISTINCT right after SELECT
        sql = re.sub(r'(?i)\bSELECT\b', 'SELECT DISTINCT', sql, count=1)
    return sql


def has_not_in(sql: str) -> bool:
    return bool(re.search(r'\bNOT\s+IN\b', sql, flags=re.IGNORECASE))


def fix_not_in_case(d: Datapoint, sql: str) -> str:
    csql = d.state.concrete_sql
    if csql is not None and has_not_in(csql):
        pattern = r'\bNOT\s+("?\w+"?)\s+IN\b'
        replacement = r'\1 NOT IN'
        return re.sub(pattern, replacement, sql, flags=re.IGNORECASE)
    return sql


def fix_double_single_quotes(row, sql: str) -> str:
    res = re.sub(r" ''", " '", sql)
    res = re.sub(r"'' ", "'", res)
    return res


FIX_FUNS = [
    fix_unmatched_double_quotes,
    fix_backtick_columns,
    fix_trailing_distinct,
    fix_not_in_case,
    fix_double_single_quotes
]


def final_fix_sql(dp: Datapoint, sql: str) -> str:
    for fix_fun in FIX_FUNS:
        sql = fix_fun(dp, sql)
    return sql


@requires({'pred_sql'})
@provides({'pred_sql'})
class FinalFix(PipelineStage):
    async def _process_internal_single(self, d: Datapoint) -> Dict[str, Any]:
        sql = d.state.pred_sql
        sql = final_fix_sql(d, sql)
        return {'pred_sql': sql}
