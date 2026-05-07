import sqlite3
import os
from typing import Tuple, List, Any, Optional

class SqliteFacade:
    def __init__(self, db_dir: str):
        self.db_dir = db_dir

    def exec_query_sync(self, db_id: str, query: str) -> Tuple[Optional[List[Any]], Optional[str]]:
        db_path = os.path.join(self.db_dir, db_id, f"{db_id}.sqlite")
        if not os.path.exists(db_path):
             # Try bird format: db_dir/db_id/db_id.sqlite
             pass
        
        try:
            conn = sqlite3.connect(db_path)
            cursor = conn.cursor()
            cursor.execute(query)
            res = cursor.fetchall()
            conn.close()
            return res, None
        except Exception as e:
            return None, str(e)
