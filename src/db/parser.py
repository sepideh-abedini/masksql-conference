from sqlglot import exp
from sqlglot import parse_one
from sqlglot.expressions import Identifier
from sqlglot.optimizer import build_scope
from loguru import logger

from src.db.schema_repo import DatabaseSchema


def find_matching_tables(col, tables, schema: DatabaseSchema):
    c = f"[{col}]"
    matching_tables = set()
    for table in tables:
        t = f"[{table}]"
        schema_table = schema.tables[t]
        if c in schema_table:
            matching_tables.add(table)
    return matching_tables


def iterate_scopes(sql, schema: DatabaseSchema):
    ast = parse_one(sql, read="tsql")
    root_scope = build_scope(ast)
    fixed = False
    for i, scope in enumerate(root_scope.traverse()):
        cols = scope.columns
        tables = scope.tables
        alias_map = dict()
        to_alias = dict()
        table_names = set()
        for table in tables:
            alias = table.alias
            table_names.add(table.name)
            if alias:
                alias_map[alias] = table.name
                to_alias[table.name] = alias
            else:
                alias_map[table.name] = table.name
        logger.debug("--------------")
        for col in cols:
            col_table = col.table
            col_name = col.this
            if isinstance(col_name, Identifier):
                col_name = col_name.name
            if col_table in alias_map:
                col_table = alias_map[col_table]
            matching_tables = find_matching_tables(col_name, table_names, schema)
            # if col_table.strip() == "":
            #     continue
            if col_table in matching_tables:
                continue
            logger.debug(f"Found invalid col: {col_table} {col}")
            if len(matching_tables) == 1:
                logger.debug(f"Found matching table: {matching_tables} {col}")
                matching_table = matching_tables.pop()
                if matching_table in to_alias:
                    matching_table = to_alias[matching_table]
                col.set("table", exp.to_identifier(matching_table))
                logger.debug(f"Changed table: {col_table} -> {matching_table} {col}")
                fixed = True

        if fixed:
            sql = ast.sql(dialect="sqlite")
    return sql


def fix_inconsistent_column_names(sql: str, schema_items: list[str]):
    ast = parse_one(sql, read="mysql")
    for node in ast.walk():
        if isinstance(node, exp.Column):
            col_identifier = node.sql()
            col_identifier = normalize_identifier(col_identifier)
            exists = False
            if f"COLUMN:{col_identifier}" in schema_items:
                exists = True
            if not exists:
                col = col_identifier.split(".")[1]
                if "_" in col:
                    new_col = col.replace("_", " ")
                    new_col_identifier = col_identifier.replace(col, new_col)
                    if f"COLUMN:{new_col_identifier}" in schema_items:
                        new_node = parse_one(new_col_identifier, into=exp.Column, dialect="tsql")
                        node.replace(new_node)
                        logger.info(f"COLUMN UPDATED -> {node.sql()} -> {new_node.sql()}")
    sql = ast.sql(dialect="sqlite")
    return sql


def normalize_identifier(identifier: str):
    parts = identifier.split(".")
    normalized = []
    for part in parts:
        if "\"" in part:
            part = part.strip("\"")
        if "[" not in part:
            part = f"[{part}]"
        normalized.append(part)
    final = ".".join(normalized)
    return final


def lookup_col(actual_to_symbol: dict[str, str], identifier: str):
    identifier = normalize_identifier(identifier)
    if identifier in actual_to_symbol:
        col_symbol = actual_to_symbol[identifier]
        table_identifier = identifier.split(".")[0]
        table_symbol = actual_to_symbol[table_identifier]
        return f"{table_symbol}.{col_symbol}"
    logger.debug(f"Column not found: {identifier}")
    return "COLUMN"


def lookup_table(actual_to_symbol: dict[str, str], identifier: str):
    identifier = normalize_identifier(identifier)
    if "." in identifier:
        raise RuntimeError(f"Invalid table identifier: {identifier}")
    if identifier in actual_to_symbol:
        table_symbol = actual_to_symbol[identifier]
        return table_symbol
    logger.debug(f"Table not found: {identifier}")
    return "TABLE"


def traverse_sql(sql: str, actual_to_symbol: dict[str, str]):
    logger.debug("-" * 100 + "TRAVERSE SQL")
    ast = parse_one(sql, read="tsql")
    all_fully_qualified = all(
        column.table is not None
        for column in ast.find_all(exp.Column)
    )
    if not all_fully_qualified:
        raise RuntimeError(f"Not all columns are fully qualified: {sql}")

    literal_idx = 1
    for node in ast.walk():
        if isinstance(node, exp.Column):
            symbol = lookup_col(actual_to_symbol, node.sql())
            new_node = parse_one(symbol, into=exp.Column, dialect="tsql")
            node.replace(new_node)
            logger.debug(f"COLUMN -> {node.sql()} -> {new_node.sql()}")
        elif isinstance(node, exp.Table):
            symbol = lookup_table(actual_to_symbol, node.sql())
            new_node = parse_one(symbol, into=exp.Table, dialect="tsql")
            node.replace(new_node)
            logger.debug(f"TABLE -> {node.sql()} -> {new_node.sql()}")
        elif isinstance(node, exp.Literal):
            literal_symbol = f"LITERAL_{literal_idx}"
            literal_idx += 1
            if node.is_string:
                new_node = exp.Literal.string(literal_symbol)
            else:
                new_node = exp.Literal.number(literal_symbol)
            node.replace(new_node)
            logger.debug(f"LITERAL -> {node.sql()} -> {new_node.sql()}")
    symbolic_sql = ast.sql(dialect="sqlite")
    logger.debug(f"OLD SQL: {sql}")
    logger.debug(f"NEW SQL: {symbolic_sql}")
    logger.debug("         ")
    logger.debug("-" * 100)
    return symbolic_sql
