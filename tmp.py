from src.db.parser import iterate_scopes, traverse_sql
from src.db.schema_repo import DatabaseSchemaRepo
from src.pipeline.pipes.experimental.add_symbolic_local_sql import qualify_tables

sql = "SELECT [full_name] FROM [person] WHERE [height] = (SELECT MAX([height]) FROM [person])"
db_id = "olympics"
repo = DatabaseSchemaRepo("data/bird_300_alt/tables.json")
schema = repo.dbs[db_id]

actual_to_symbol = {
    "[person]": "[T1]",
    # "[person].[full_name]": "[C1]",
    "[person].[height]": "[C2]"
}

symbolic_sql = sql
symbolic_sql = iterate_scopes(symbolic_sql, schema)
symbolic_sql = traverse_sql(symbolic_sql, actual_to_symbol)
# symbolic_sql = qualify_tables(symbolic_sql, schema.to_sqlglot_schema())
# symbolic_sql = iterate_scopes(symbolic_sql, schema)

print(symbolic_sql)
