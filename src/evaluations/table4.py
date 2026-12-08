from src.evaluations.table import Column, Row, Table
from src.scores.attack_metrics import DomainInferenceAccuracy, SchemaReconAccuracy, TokenReconAccuracy
from src.scores.masking_recall import MaskingRecall
from src.scores.metrics import ExecAcc, SchemaReid


def links_columns(gold: bool, suffix: str) -> list[Column]:
    return [
        Column(f"EA{suffix}", ExecAcc, ds="data/ds2", gold=gold),
        Column(f"SIA50 DS2{suffix}", SchemaReid, ds="data/ds2", gold=gold),
        Column(f"SIA50 DS1{suffix}", SchemaReid, ds="data/ds1", gold=gold),
        Column(f"MR{suffix}", MaskingRecall, ds="data/ds2", gold=gold),
        Column(f"TRA{suffix}", TokenReconAccuracy, ds="data/ds2", gold=gold),
        Column(f"DIA{suffix}", DomainInferenceAccuracy, ds="data/ds2", gold=gold),
        Column(f"SRA{suffix}", SchemaReconAccuracy, ds="data/ds2", gold=gold),
    ]


class Table4(Table):
    name = "t4"
    config = "configs/eval/tables/t4.yaml"
    header = "Mechanism"
    rows = [
        Row("Abstraction", masking="abs"),
        Row("Hashing", masking="hash"),
        Row("FPE", masking="fpe"),
        Row("mLDP", masking="dp"),
    ]
    columns = links_columns(False, "") + links_columns(True, " GT")
