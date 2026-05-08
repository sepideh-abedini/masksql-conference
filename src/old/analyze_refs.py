import asyncio
import re
from dataclasses import dataclass
from typing import List, Dict, Optional

import sqlglot
from loguru import logger
from sqlglot import parse_one, exp

from src.conf.expr_conf_tpl import ExperimentConfig
from src.pipeline.stage import PipelineStage
from src.store.dp_repo import Datapoint, State
from src.pipe.schema_repo import DatabaseSchema
from src.sql_ref_fix import iterate_scopes


@dataclass
class SqlMeta:
    tables: List[str]
    columns: List[str]
    literals: List[str]

    @property
    def schema_items(self):
        return list(map(lambda t: f"TABLE:{t}", self.tables)) + list(map(lambda c: f"COLUMN:{c}", self.columns))

    @property
    def values(self):
        return self.literals


def fix_wrong_columns(sql, schema: DatabaseSchema):
    ast = parse_one(sql, read="tsql")
    all_sql_tables = set()
    for table_name in ast.find_all(exp.Table):
        all_sql_tables.add(table_name)
    sql_cols = set()
    for c_name in ast.find_all(sqlglot.exp.Column):
        sql_cols.add(c_name)

    alias_to_table = dict()
    for t in all_sql_tables:
        if t.alias:
            alias_to_table[t.alias] = t.name

    sql_tables = set()
    for t in all_sql_tables:
        if not t.name in alias_to_table:
            sql_tables.add(t.name)

    col_to_table = dict()
    for col in sql_cols:
        col_tables = set()
        for table_name in all_sql_tables:
            if col.table in [table_name.name, table_name.alias]:
                col_tables.add(table_name)
        if len(col_tables) != 1:
            logger.warning(f"Num tables for col:{col.name} != 1")
            continue
        col_to_table[col] = col_tables.pop()

    invalid_cols = dict()
    for col, table_name in col_to_table.items():
        if f"[{col.name}]" not in schema.tables[f"[{table_name.name}]"]:
            invalid_cols[col] = table_name

    fixed_col_to_table = dict()
    for col, table_name in invalid_cols.items():
        matching_tables = set()
        for table, cols in schema.tables.items():
            if f"[{table_name.name}]" == table:
                continue
            if table.strip("[]") not in sql_tables:
                continue
            for c_name, c_data in schema.tables[table].items():
                if f"[{col.name}]" == c_name:
                    matching_tables.add(table)
                    break
        if len(matching_tables) == 1:
            matched_table_name = matching_tables.pop()
            fixed_col_to_table[col] = matched_table_name
            logger.info(f"Found match for col:{col}, {table_name} -> {matched_table_name}")
            continue
        elif len(matching_tables) == 0:
            logger.warning(f"No matching table found for column:{col}")
        elif len(matching_tables) > 1:
            logger.warning(f"More than one table matches column:{col}: {matching_tables}")

    for col, table_name in fixed_col_to_table.items():
        for table in all_sql_tables:
            if f"[{table.name}]" == table_name:
                col.set("table", table.alias_or_name)

    new_sql = ast.sql(dialect="sqlite")
    return new_sql


def fix_sql(row):
    schema = DatabaseSchema.from_yaml(row['schema'])
    sql = fix_wrong_columns(row['pred_sql'], schema)
    return sql


class FixInvalidColumnReferences(PipelineStage):
    def __init__(self, conf: ExperimentConfig, prop):
        super().__init__(conf)
        self.prop = prop

    async def _process_internal(self, dp: Datapoint) -> State:
        row = dp.state
        try:
            # schema = DatabaseSchema.from_yaml(row['schema'])
            schema = DatabaseSchema.from_yaml(row['orig_schema'])
            sql = row[self.prop]
            sql = iterate_scopes(sql, schema)
            # sql = fix_sql(row)
            row[self.prop] = sql
            row.setdefault('sql_versions', []).append(sql)
        except Exception as e:
            logger.debug(f"Failed to fix col references: {e}")
        return row


class FixStringLiteral(PipelineStage):

    @staticmethod
    def fix_sql_quotes_ws(sql):
        pattern = r"(?<=\s)'(.*?)'"
        return re.sub(pattern, lambda m: "'" + m.group(1).replace("'", "''") + "'", sql)

    async def _process_internal(self, dp: Datapoint) -> State:
        row = dp.state
        try:
            sql = FixStringLiteral.fix_sql_quotes_ws(row['pred_sql'])
            row['pred_sql'] = sql
        except Exception as e:
            logger.debug(f"Failed to fix col references: {e}")
        return row


class MatchLiteralsWithQuestion(PipelineStage):

    async def _process_internal(self, dp: Datapoint) -> State:
        row = dp.state
        try:
            question = row['question']
            evidence = row.get('evidence', '')
            sql = row['pred_sql']
            ast = parse_one(sql, read="tsql")
            literals = [node for node in ast.find_all(exp.Literal)]
            for l in literals:
                match = find_str(evidence, l.this)
                if match is None:
                    match = find_str(question, l.this)
                if match is not None and match != l.this:
                    l.set('this', match)
            new_sql = ast.sql(dialect="sqlite")
            row['pred_sql'] = new_sql
        except Exception as e:
            logger.debug(f"Failed to match literals: {e}")
        return row


def find_str(text: str, s: str) -> Optional[str]:
    result = re.findall(
        rf'(?<!\w){re.escape(s)}(?!\w)',
        text,
        flags=re.IGNORECASE
    )
    if len(result) == 0:
        return None
    return result[-1]


async def main():
    conf = None # Mock or load if needed
    literal_fixer = MatchLiteralsWithQuestion(conf)
    row = {
        "question": "what is the DoO?",
        "evidence": "",
        "pred_sql": "SELECT x from bar where y = 2 and z = 'doo'"
    }
    dp = Datapoint(input={}, state=row)
    print(row['pred_sql'])
    res = await literal_fixer._process_internal(dp)
    fixed = row['pred_sql']
    print(fixed)
    assert "DoO" in fixed

    column_fixer = FixInvalidColumnReferences(conf, 'pred_sql')
    row = {
        "pred_sql": "SELECT T1.major_name, T2.department FROM member AS T1 INNER JOIN major AS T2 ",
        "schema": "'[attendance]':\n  '[link_to_event]':\n    foreign_key: '[event].[event_id]'\n    primary_key: true\n    type: text\n  '[link_to_member]':\n    foreign_key: '[member].[member_id]'\n    primary_key: true\n    type: text\n'[budget]':\n  '[budget_id]':\n    primary_key: true\n    type: text\n  '[link_to_event]':\n    foreign_key: '[event].[event_id]'\n    type: text\n'[event]':\n  '[event_id]':\n    primary_key: true\n    type: text\n  '[location]': text\n  '[notes]': text\n  '[status]': text\n  '[type]': text\n'[expense]':\n  '[expense_id]':\n    primary_key: true\n    type: text\n  '[link_to_member]':\n    foreign_key: '[member].[member_id]'\n    type: text\n'[major]':\n  '[college]': text\n  '[department]': text\n  '[major_id]':\n    primary_key: true\n    type: text\n  '[major_name]': text\n'[member]':\n  '[email]': text\n  '[first_name]': text\n  '[last_name]': text\n  '[link_to_major]':\n    foreign_key: '[major].[major_id]'\n    type: text\n  '[member_id]':\n    primary_key: true\n    type: text\n  '[zip]':\n    foreign_key: '[zip_code].[zip_code]'\n    type: integer\n'[zip_code]':\n  '[city]': text\n  '[county]': text\n  '[state]': text\n  '[type]': text\n  '[zip_code]':\n    primary_key: true\n    type: integer\n",
    }
    dp = Datapoint(input={}, state=row)
    print(row['pred_sql'])
    res = await column_fixer._process_internal(dp)
    fixed = row['pred_sql']
    print(fixed)
    assert "T2.major_name" in fixed

    string_fixer = FixStringLiteral(conf)
    row = {
        "pred_sql": "SELECT COUNT(DISTINCT T1.[link_to_member]) FROM [attendance] AS T1 JOIN [event] AS T2 ON T1.[link_to_event] = T2.[event_id] WHERE T2.[event_name] = 'Women''s Soccer'",
    }
    dp = Datapoint(input={}, state=row)
    print(row['pred_sql'])
    res = await string_fixer._process_internal(dp)
    fixed = row['pred_sql']
    print(fixed)
    # assert "T2.major_name" in fixed

    # sql = "SELECT T2.[first_name], T2.[last_name] FROM [budget] AS T1 JOIN [event] AS T2 ON T1.[link_to_event] = T2.[event_id] JOIN [member] AS T3 ON T1.[budget_id] = T3.[member_id] WHERE T2.[event_name] = 'Yearly Kickoff'"
    # schema = "'[budget]':\n  '[budget_id]':\n    primary_key: true\n    type: text\n  '[category]': text\n  '[link_to_event]':\n    foreign_key: '[event].[event_id]'\n    type: text\n  '[remaining]': real\n  '[spent]': real\n'[event]':\n  '[event_id]':\n    primary_key: true\n    type: text\n  '[event_name]': text\n  '[location]': text\n  '[notes]': text\n  '[type]': text\n'[major]':\n  '[college]': text\n  '[department]': text\n  '[major_id]':\n    primary_key: true\n    type: text\n  '[major_name]': text\n'[member]':\n  '[first_name]': text\n  '[last_name]': text\n  '[link_to_major]':\n    foreign_key: '[major].[major_id]'\n    type: text\n  '[member_id]':\n    primary_key: true\n    type: text\n  '[zip]':\n    foreign_key: '[zip_code].[zip_code]'\n    type: integer\n'[zip_code]':\n  '[zip_code]':\n    primary_key: true\n    type: integer\n"
    # analyze_refs({'query': sql, 'schema': schema})


if __name__ == '__main__':
    asyncio.run(main())
