import os

from src.utils.json_utils import read_json

ds = "bs/alt"

schema_options = set()
for f in os.listdir(f"data/{ds}/extra/schemas_60"):
    if f.endswith(".yaml"):
        schema_options.add(f.split(".")[0])

questions = read_json(f"data/{ds}/questions.json")
db_ids = set(map(lambda x: x["db_id"], questions))
print(len(schema_options))
print(len(db_ids))
print(db_ids.difference(schema_options))
print(schema_options.difference(db_ids))
