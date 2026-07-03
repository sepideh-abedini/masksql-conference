from contextlib import suppress
from dataclasses import dataclass

from loguru import logger
from sqlglot import parse_one, exp
from sqlglot.optimizer.qualify import qualify

from src.db.schema_repo import DatabaseSchema


def extract_literal_nodes(sql, dialect='tsql'):
    ast = parse_one(sql, read=dialect)
    predicate_literals = []
    for node in ast.find_all(exp.Literal):
        is_predicate = False
        ancestor = node.parent
        while ancestor:
            if isinstance(ancestor, (exp.Where, exp.Having)):
                is_predicate = True
                break
            if isinstance(ancestor, exp.Join):
                is_predicate = True
                break

            if isinstance(ancestor, exp.When):
                if node in ancestor.this.find_all(exp.Literal):
                    is_predicate = True
                break
            if isinstance(ancestor, exp.If):
                if node in ancestor.this.find_all(exp.Literal):
                    is_predicate = True
                break

            if isinstance(ancestor, exp.Select):
                break

            if isinstance(ancestor, (exp.Order, exp.Group)):
                break

            ancestor = ancestor.parent

        if is_predicate:
            predicate_literals.append(node)

    return predicate_literals


def extract_literals(sql):
    literals = []
    with suppress(Exception):
        literal_nodes = extract_literal_nodes(sql)
        literals = [node.this for node in literal_nodes]
    with suppress(Exception):
        ln = extract_literal_nodes(sql, dialect='mysql')
        ln_literals = [node.this for node in ln]
        for l in ln_literals:
            if l not in literals:
                literals.append(l)
    return literals


def is_rel_expr_exact(literal_node):
    node = literal_node.parent
    if isinstance(node, exp.EQ):
        return node.left == literal_node or node.right == literal_node

    if isinstance(node, exp.NEQ):
        return node.left == literal_node or node.right == literal_node

    if isinstance(node, exp.In):
        return node.this == literal_node

    return False


def find_related_column(literal_node):
    parent = literal_node.parent

    if not parent:
        return None

    if isinstance(parent, exp.Binary):
        if parent.right == literal_node:
            return parent.left
        elif parent.left == literal_node:
            return parent.right

    elif isinstance(parent, exp.In):
        return parent.this

    elif isinstance(parent, exp.Between):
        return parent.this

    elif isinstance(parent, exp.When):
        grandparent = parent.parent
        if isinstance(grandparent, exp.Case) and grandparent.this:
            return grandparent.this

    return None


def extract_literal_to_col_map(sql):
    literals = extract_literal_nodes(sql)
    literal_to_col = {}
    for node in literals:
        related_col = find_related_column(node)
        literal_to_col[node.this] = related_col
    return literal_to_col


def new_qualify(sql: str) -> str:
    ast = parse_one(sql, read="tsql")


def qualify_sql(sql: str) -> str:
    ast = parse_one(sql, read="tsql")
    qualified_sql = qualify(ast, expand_stars=False, quote_identifiers=False, identify=False, dialect="sqlite").sql()
    return qualified_sql


def extract_alias_map(sql):
    alias_map = {}
    ast = parse_one(sql, read="tsql")

    for table in ast.find_all(exp.Table):
        alias = table.alias
        if alias:
            alias_map[alias] = table.name
        else:
            alias_map[table.name] = table.name
    return alias_map


def get_all_columns(sql):
    columns = []
    ast = parse_one(sql, read="tsql")

    for col in ast.find_all(exp.Column):
        columns.append(col)
    return columns


def get_non_join_columns(sql):
    ast = parse_one(sql, read="tsql")
    columns = []

    for col in ast.find_all(exp.Column):
        if not col.find_ancestor(exp.Join):
            # print(f"NON-JOIN: {col}")
            columns.append(col)
        # else:
        #     print(f"JOIN: {col}")

    return columns


# def get_non_join_columns(sql):
#     ast = parse_one(sql, read="tsql")
#     join_key_ids = set()
#
#     join_cols = []
#     for join in ast.find_all(exp.Join):
#         on_condition = join.args.get("on")
#         if on_condition:
#             for col in on_condition.find_all(exp.Column):
#                 join_cols.append(col)
#                 join_key_ids.add(id(col))
#     all_columns = get_all_columns(sql)
#     print(join_key_ids)
#     print([id(c) for c in all_columns])
#     print(sql)
#     # print(all_columns)
#     # print(join_cols)
#     # print("BEFORE: ",len(all_columns))
#     columns = []
#     for col in all_columns:
#         if id(col) not in join_key_ids:
#             columns.append(col)
#     print("AFTER: ",len(columns))
#
#     return columns


@dataclass
class ColRef:
    table: str | None
    col: str

    def __str__(self):
        if self.table is None:
            return self.col
        return f"{self.table}.{self.col}"

    def __repr__(self):
        return self.__str__()

    def brace_wrap(self):
        if self.table is None:
            return ColRef(None, f"[{self.col}]")
        return ColRef(f"[{self.table}]", f"[{self.col}]")


class SqlParser:
    def __init__(self, schema: DatabaseSchema, sql: str, qualify: bool = True):
        self.schema = schema
        self.sql = sql
        if qualify:
            self.qualified_sql = self.qualify_sql()
        else:
            self.qualified_sql = sql
        self.alias_map = extract_alias_map(self.qualified_sql)
        self.literal_to_col_map = self.get_literal_to_col_map()

    def qualify_sql(self) -> str:
        ast = parse_one(self.sql, read="tsql")
        sqlglot_schema = self.schema.to_sqlglot_schema()
        qualified_sql = qualify(ast, schema=sqlglot_schema, dialect="tsql")
        return qualified_sql.sql()

    def find_single_table_for_column(self, col_name: str) -> str | None:
        if not col_name.startswith("["):
            col_name = f"[{col_name}]"
        candidate_tables = []
        is_a_key = False
        for table, cols in self.schema.tables.items():
            if table.strip("[]") not in self.used_tables:
                continue
            for col, col_data in cols.items():
                if col == col_name:
                    candidate_tables.append(table)
                    if isinstance(col_data, dict) and ("primary_key" in col_data or "foreign_key" in col_data):
                        is_a_key = True
                    else:
                        is_a_key = False

        if len(candidate_tables) == 1:
            return candidate_tables[0]
        elif len(candidate_tables) > 1 and is_a_key:
            logger.info(f"More than one table for {col_name}: {candidate_tables}, since its a key, picking one!")
            return candidate_tables[0]
        else:
            logger.warning(f"No unique table for {col_name}: {candidate_tables}")
            return None

    @property
    def used_tables(self):
        return list(set(self.alias_map.values()))

    def get_literal_to_col_map(self):
        literal_to_col_nodes = extract_literal_to_col_map(self.qualified_sql)
        literal_to_col_map = dict()
        for k, v in literal_to_col_nodes.items():
            if v is None:
                literal_to_col_nodes[k] = None
            else:
                col_name = v.name
                col_name = col_name.lower()
                table_ref = None
                table_name = None
                if hasattr(v, "table"):
                    table_name = v.table
                if not table_name:
                    if col_name.strip("[]") != "":
                        table_name = self.find_single_table_for_column(col_name)
                if table_name and table_name.strip("[]") in self.alias_map:
                    table_ref = self.alias_map[table_name.strip("[]")]
                    table_ref = table_ref.lower()
                col_ref = ColRef(table_ref, col_name)
                if str(col_ref) != "":
                    literal_to_col_map[k] = col_ref
        return literal_to_col_map

    def get_literal_to_schema_item(self):
        literal_map = self.get_literal_to_col_map()
        return list(f"VALUE:{str(v.brace_wrap())}:{k}" for k, v in literal_map.items())

    def get_tables_schema_items(self):
        schema_items = []
        for table_name in self.alias_map.values():
            table_name = table_name.lower()
            table_name = f"[{table_name.strip('[]')}]"
            schema_items.append(f"TABLE:{table_name}")
        return schema_items

    def get_columns_schema_items(self):
        # all_columns = get_all_columns(self.qualified_sql)
        all_columns = get_non_join_columns(self.qualified_sql)
        col_refs = []
        for col in all_columns:
            col_name = col.name
            col_name = col_name.lower()
            table_ref = None
            table_name = None
            if hasattr(col, "table"):
                table_name = col.table
            if not table_name:
                if col_name.strip("[]") != "":
                    table_name = self.find_single_table_for_column(col_name)
            if table_name and table_name.strip("[]") in self.alias_map:
                table_ref = self.alias_map[table_name.strip("[]")]
                table_ref = table_ref.lower()
            if table_ref is None:
                logger.warning(f"No table found for column: {col_name}")
            col_ref = ColRef(table_ref, col_name)
            col_refs.append(col_ref)

        schema_items = set()
        for col_ref in col_refs:
            schema_items.add(f"COLUMN:{str(col_ref.brace_wrap())}")
        # print(schema_items)
        return list(schema_items)
        # return { k: f"VALUE:{str(v.brace_wrap())}:{k}" for k,v in literal_map.items() }
