from src.evaluations.table import Column, Row, Table
from src.scores.attack_metrics import DomainInferenceAccuracy, SchemaReconAccuracy, TokenReconAccuracy
from src.scores.masking_recall import MaskingRecall
from src.scores.metrics import ExecAcc, SchemaReid


class Table4(Table):
    name = "t4"
    config = "configs/eval/tables/t4.yaml"
    header = "Mechanism"
    where = {"gold": False}
    rows = [
        Row("Abstraction", masking="abs"),
        Row("Hashing", masking="hash"),
        Row("FPE", masking="fpe"),
        Row("mLDP", masking="dp"),
    ]
    columns = [
        Column("EA", ExecAcc(), ds="data/ds2"),
        Column("SIA50 DS2", SchemaReid(), ds="data/ds2"),
        Column("SIA50 DS1", SchemaReid(), ds="data/ds1"),
        Column("MR", MaskingRecall(), ds="data/ds2"),
        Column("TRA", TokenReconAccuracy(), ds="data/ds2"),
        Column("DIA", DomainInferenceAccuracy(), ds="data/ds2"),
        Column("SRA", SchemaReconAccuracy(), ds="data/ds2"),
    ]


class Table4Gold(Table4):
    name = "t4-gold"
    where = {"gold": True}
    columns = Table4.columns[1:]
