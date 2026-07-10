from typing import List, Tuple

from src.pipeline.pipes.experimental.exec_acc import ExecAcc
from src.pipeline.pipes.experimental.list_matcher import match_lists_of_lists_full


def normalize(rs: list[tuple]):
    if rs is None:
        return rs
    result = []
    for row in rs:
        vals = []
        for v in row:
            if isinstance(v, (int, float)):
                v = round(v, 6)
            vals.append(str(v))
        result.append(tuple(vals))
    return result

class StrictExecAcc(ExecAcc):
    def check_equi(self, rs1: List[Tuple], rs2: List[Tuple]):
        return rs1 == rs2

# Rules:
# 1- Ignore row order -> mapping
# 2- Ignore duplicate rows -> set
# 1- Ignore column type -> str, rounding
# 1- Ignore column order -> mapping
# 1- Ignore column affiliation -> mapping
# 1- Ignore column overlap -> mapping
class FullRelaxedExecAcc(ExecAcc):
    def check_equi(self, rs1: List[Tuple], rs2: List[Tuple]):
        rs1 = list(set(rs1))
        rs2 = list(set(rs2))
        rs1 = normalize(rs1)
        rs2 = normalize(rs2)
        if len(rs1) != len(rs2):
            return False
        if len(rs1) * len(rs2) > 1_000_000:
            return False
        f_match = match_lists_of_lists_full(rs1, rs2)
        if f_match is not None:
            return True
        b_match = match_lists_of_lists_full(rs2, rs1)
        return b_match is not None
