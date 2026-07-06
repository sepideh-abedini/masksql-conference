import sqlglot
from sqlglot import parse_one

from src.db.schema_repo import DatabaseSchemaRepo
from src.pipeline.pipes.experimental.construct_sql import fix_single_quote_in_str
from src.utils.sql_util import table_to_ddl

repo = DatabaseSchemaRepo("data/bird_300_alt_v2/tables.json", "local/databases")

db_id = "olympics"
schema = repo.dbs[db_id]

# print(schema.to_ddl())

table = list(schema.tables.keys())[0]

ddl = table_to_ddl(table, schema.tables[table])

print(ddl)

parse_one(ddl, read="sqlite")

print(schema.to_ddl())
