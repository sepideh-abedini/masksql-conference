from abc import abstractmethod, ABC
from typing import List, Tuple

from src.db.sqlite_facade import SqliteFacade


class ExecAcc(ABC):
    def __init__(self, database_dir):
        self.dbf = SqliteFacade(database_dir)

    @abstractmethod
    def check_equi(self, rs1: List[Tuple], rs2: List[Tuple]):
        pass

    def calc(self, gold: str, pred: str, db_id: str) -> int:
        gold_sql_exec_res, gold_err = self.dbf.execute_with_timeout(db_id, gold, 15)
        pred_sql_exec_res, pred_err = self.dbf.execute_with_timeout(db_id, pred, 15)

        if gold_sql_exec_res is None:
            raise RuntimeError(f"Gold result is None!")
        if pred_sql_exec_res is None:
            return 0
        if self.check_equi(pred_sql_exec_res, gold_sql_exec_res):
            return 1
        else:
            return 0
