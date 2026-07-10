from datetime import datetime
from functools import wraps

from loguru import logger

import re


def get_sql_type(type_str: str):
    match type_str:
        case "integer" | "number":
            return "INT"
        case "real":
            return "FLOAT"
        case "text":
            return "TEXT"
        case "blob":
            return "BLOB"
        case _:
            if "date" in type_str or "time" in type_str:
                return "DATE"
            else:
                raise RuntimeError(f"Unknown type {type_str}")


SIMPLE_COLUMN_FORMAT = "{col_name} {col_type}"
PRIMARY_KEY_FORMAT = "{col_name} {col_type} PRIMARY KEY"
FOREIGN_KEY_FORMAT = "{col_name} {col_type} KEY REFERENCES {ref_table}({ref_col})"

CREATE_SQL_FORMAT = "CREATE TABLE {table_name} (\n\t{columns}\n)"


def column_to_ddl(name: str, spec: dict | str) -> str:
    if isinstance(spec, str):
        return SIMPLE_COLUMN_FORMAT.format(col_name=name, col_type=get_sql_type(spec))

    col_type = get_sql_type(spec['type'])
    if 'primary_key' in spec and spec['primary_key'] is True:
        return PRIMARY_KEY_FORMAT.format(col_name=name, col_type=col_type)

    if 'foreign_key' in spec:
        ref = spec['foreign_key']
        table = ref.split('.')[0]
        col = ref.split('.')[1]
        return FOREIGN_KEY_FORMAT.format(col_name=name, col_type=col_type, ref_table=table, ref_col=col)

    raise RuntimeError(f"Invalid column spec {spec}")


def table_to_ddl(name: str, columns: dict) -> str:
    col_specs = []
    for col_name, col_spec in columns.items():
        col_specs.append(column_to_ddl(col_name, col_spec))
    return CREATE_SQL_FORMAT.format(table_name=name, columns=',\n\t'.join(col_specs))
