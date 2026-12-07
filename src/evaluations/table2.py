from src.evaluations.table import Column, Row, Table, thousands
from src.scores.metrics import ExecAcc
from src.scores.usage_metrics import RemoteTokenUsage

EA = ExecAcc
TU = RemoteTokenUsage
SLM = {"models.sql_gen": "mistralai/ministral-8b-2512"}
LLM = {"models.sql_gen": "openai/gpt-4.1-mini"}


class Table2(Table):
    name = "t2"
    config = "configs/eval/tables/t2.yaml"
    header = "Method"
    rows = [
        Row("Direct SLM", text={"Trusted": "Yes", "DS2 TU": "–", "DS1 TU": "–"}, pipe="direct", **SLM),
        Row("MaskSQL", text={"Trusted": "Yes"}, pipe="full"),
        Row("Direct LLM", text={"Trusted": "No"}, pipe="direct", **LLM),
    ]
    columns = [
        Column("DS2 EA", EA, ds="data/ds2"),
        Column("DS2 TU", TU, thousands, ds="data/ds2"),
        Column("DS1 EA", EA, ds="data/ds1"),
        Column("DS1 TU", TU, thousands, ds="data/ds1"),
    ]


class Table2MinistralGpt(Table):
    name = "t2-ministral-gpt"
    config = "configs/eval/tables/t2-ministral-gpt.yaml"
    header = "Method"
    rows = [
        Row("Direct SLM", text={"Trusted": "Yes", "TU": "–"}, pipe="direct", **SLM),
        Row("MaskSQL", text={"Trusted": "Yes"}, pipe="full"),
        Row("Direct LLM", text={"Trusted": "No"}, pipe="direct", **LLM),
    ]
    columns = [
        Column("EA", EA, ds="data/ds2"),
        Column("TU", TU, thousands, ds="data/ds2"),
    ]
