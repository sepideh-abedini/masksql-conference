import os
import shutil

import tqdm

from src.utils.json_utils import read_json

orig_data = read_json("data/bs/orig/questions.json")
alt_data = read_json("data/bs/alt/questions.json")

orig_db_ids = set(map(lambda x: x["db_id"], orig_data))
alt_db_ids = set(map(lambda x: x["db_id"], alt_data))

print("Orig: ", len(orig_db_ids))
print("Alt: ", len(alt_db_ids))

all_dbs = orig_db_ids.union(alt_db_ids)

os.makedirs("loca/bs/databases", exist_ok=True)

for db_id in tqdm.tqdm(all_dbs, total=len(all_dbs)):
    print("Copying: ", db_id, end="")
    shutil.copytree("local/databases/" + db_id, "local/bs/databases/" + db_id)
