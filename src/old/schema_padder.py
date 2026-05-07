import random

from src.db.schema_repo import DatabaseSchema


# _next_idx = 0


class SchemaPadder:
    def __init__(self):
        self._next_idx = 0

    def get_idx(self):
        # global _next_idx
        self._next_idx += 1
        return self._next_idx

    def get_random_type(self):
        types = ["text", "integer"]
        return random.choice(types)

    def add_table(self, schema: DatabaseSchema, num_cols: int):
        table_name = f"[PAD_TABLE_{self.get_idx()}]"
        table = dict()
        for i in range(num_cols):
            col_name = f"[PAD_COL_{self.get_idx()}]"
            col_type = self.get_random_type()
            table[col_name] = col_type
        schema.tables[table_name] = table
        return schema

    def add_cols(self, schema: DatabaseSchema, table: str, target_cols: int):
        table_data = schema.tables[table]
        new_cols = target_cols - len(table_data)
        for i in range(new_cols):
            col_name = f"[PAD_COL_{self.get_idx()}]"
            col_type = self.get_random_type()
            table_data[col_name] = col_type
        return schema
