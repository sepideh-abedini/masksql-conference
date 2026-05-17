import sqlite3
import os
import threading
from typing import Tuple, List, Any, Optional
from loguru import logger


class SqliteFacade:
    def __init__(self, db_dir: str):
        self.db_dir = db_dir

    def execute_with_timeout(self, db_id: str, sql: str, timeout_seconds: float):
        db_path = os.path.join(self.db_dir, db_id, f"{db_id}.sqlite")
        conn = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True, timeout=5)
        timer = threading.Timer(timeout_seconds, conn.interrupt)
        timer.start()
        res = None
        err = None
        try:
            cursor = conn.cursor()
            cursor.execute(sql)
            res = cursor.fetchall()
            conn.close()
        except sqlite3.OperationalError as e:
            if "interrupted" in str(e).lower():
                err = "SQLite query timed out"
                logger.error(f"SQLite query timed out: {sql}")
            else:
                err = str(e)
        except Exception as e:
            err = str(e)
        finally:
            timer.cancel()
        return res, err

    def __exec_query_sync(self, db_id: str, query: str) -> Tuple[Optional[List[Any]], Optional[str]]:
        db_path = os.path.join(self.db_dir, db_id, f"{db_id}.sqlite")
        if not os.path.exists(db_path):
            pass
        try:
            conn = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True, timeout=15)
            cursor = conn.cursor()
            cursor.execute(query)
            res = cursor.fetchall()
            conn.close()
            return res, None
        except Exception as e:
            return None, str(e)
