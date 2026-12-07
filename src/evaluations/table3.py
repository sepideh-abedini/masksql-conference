from src.evaluations.table import Column, Row, Table, decimal
from src.scores.metrics import SchemaReid, SchemaReidAdvantage

SIA = SchemaReid
ADVANTAGE = SchemaReidAdvantage


class Table3(Table):
    name = "t3"
    config = "configs/eval/tables/t3.yaml"
    header = "Metric"
    rows = [
        Row("MaskSQL SIA (%)", SIA, gold=False),
        Row("MaskSQL Adv.", ADVANTAGE, decimal, gold=False),
        Row("GT Links SIA (%)", SIA, gold=True),
        Row("GT Links Adv.", ADVANTAGE, decimal, gold=True),
    ]
    columns = [
        Column("DS2 50", ds="data/ds2", schema_options_limit=50),
        Column("DS2 100", ds="data/ds2", schema_options_limit=100),
        Column("DS2 200", ds="data/ds2", schema_options_limit=200),
        Column("DS1 50", ds="data/ds1", schema_options_limit=50),
        Column("DS1 100", ds="data/ds1", schema_options_limit=100),
        Column("DS1 200", ds="data/ds1", schema_options_limit=200),
    ]


class Table3Ds2(Table3):
    name = "t3-ds2"
    config = "configs/eval/tables/t3-ds2.yaml"
    columns = Table3.columns[:1]
