from src.evaluations.table import Column, Row, Table, thousands
from src.scores.metrics import ExecAcc
from src.scores.usage_metrics import RemoteTokenUsage

EA = ExecAcc()
TU = RemoteTokenUsage()


class Table2(Table):
    name = "t2"
    config = "configs/eval/tables/t2.yaml"
    header = "Method"
    rows = [
        Row("Direct SLM", text={"Trusted": "Yes"}, pipe="direct", direct="slm"),
        Row("MaskSQL", text={"Trusted": "Yes"}, pipe="full"),
        Row("Direct LLM", text={"Trusted": "No"}, pipe="direct", direct="llm"),
    ]
    columns = [
        Column("DS2 EA", EA, ds="data/ds2"),
        Column("DS2 TU", TU, thousands, ds="data/ds2"),
        Column("DS1 EA", EA, ds="data/ds1"),
        Column("DS1 TU", TU, thousands, ds="data/ds1"),
    ]
