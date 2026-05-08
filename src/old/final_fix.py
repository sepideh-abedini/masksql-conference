import re

from src.pipeline.stage import PipelineStage
from src.store.dp_repo import Datapoint, State


def fix_unmatched_double_quotes(row, sql: str) -> str:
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


def fix_backtick_columns(row, sql: str) -> str:
    return re.sub(r'`([^`.]+)\.([^`.]+)`', r'`\1`.`\2`', sql)


def fix_trailing_distinct(row, sql: str) -> str:
    # Check if DISTINCT is the last word (possibly followed by whitespace or semicolon)
    if re.search(r'\bDISTINCT\s*;?\s*$', sql, re.IGNORECASE):
        # Remove trailing DISTINCT
        sql = re.sub(r'\bDISTINCT\s*;?\s*$', '', sql, flags=re.IGNORECASE)
        # Insert DISTINCT right after SELECT
        sql = re.sub(r'(?i)\bSELECT\b', 'SELECT DISTINCT', sql, count=1)
    return sql


def has_not_in(sql: str) -> bool:
    return bool(re.search(r'\bNOT\s+IN\b', sql, flags=re.IGNORECASE))


def fix_not_in_case(row, sql: str) -> str:
    if 'concrete_sql' in row and has_not_in(row['concrete_sql']):
        pattern = r'\bNOT\s+("?\w+"?)\s+IN\b'
        replacement = r'\1 NOT IN'
        return re.sub(pattern, replacement, sql, flags=re.IGNORECASE)
    return sql


FIX_FUNS = [
    fix_unmatched_double_quotes,
    fix_backtick_columns,
    fix_trailing_distinct,
    fix_not_in_case
]


def final_fix_sql(row, sql: str) -> str:
    for fix_fun in FIX_FUNS:
        sql = fix_fun(row, sql)
    return sql


class FinalFix(PipelineStage):

    async def _process_internal(self, dp: Datapoint) -> State:
        row = dp.state
        sql = row['pred_sql']
        sql = final_fix_sql(row, sql)
        row['pred_sql'] = sql
        return row
