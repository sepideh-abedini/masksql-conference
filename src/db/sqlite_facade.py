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
                logger.warning(f"SQLite query timed out: {sql}")
            else:
                err = str(e)
                logger.debug(f"SQLite query failed on {db_id}: {e}\n{sql}")
        except Exception as e:
            err = str(e)
            logger.debug(f"SQLite query failed on {db_id}: {e}\n{sql}")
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
        except sqlite3.OperationalError as e:
            raise Exception(f"SQLite query failed: {e}\n\tQuery:{query}\n\tDBID:{db_id}\n\tDB:{db_path}")
        except Exception as e:
            logger.debug(f"SQLite query failed on {db_id}: {e}\n{query}")
            return None, str(e)

    def get_values_in_column(self, db_id: str, table: str, column: str, limit: int = 5) -> List[str]:
        if limit > 0:
            sql = f"SELECT DISTINCT {column} FROM {table} WHERE {column} IS NOT NULL LIMIT {limit}"
        else:
            sql = f"SELECT DISTINCT {column} FROM {table} WHERE {column} IS NOT NULL"
        result, err = self.__exec_query_sync(db_id, sql)
        if err:
            logger.warning(f"Extracting values failed: {err} {sql}")
            return []
        if len(result) >= 1000:
            result = result[:1000]
        if result is None:
            return []
        values = []
        for t in result:
            values.append(t[0])
        return values
