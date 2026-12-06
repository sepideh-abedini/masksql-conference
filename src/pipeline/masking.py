from src.enc.fpe.add_symb_question_fpe import AddSymbolicQuestionFpe
from src.enc.fpe.symb_table_fpe import AddSymbolTableFpe
from src.enc.hashing.add_symb_question_hash import AddSymbolicQuestionHash
from src.enc.hashing.symb_table_hash import AddSymbolTableHash
from src.enc.tem.add_symb_question_dp import AddSymbolicQuestionDp
from src.enc.tem.symb_table_dp import AddSymbolTableDp
from src.pipeline.pipes.workshop_steps.add_sym_question_workshop import AddSymbolicQuestionWorkshop
from src.pipeline.pipes.workshop_steps.add_symb_schema_workshop import AddSymbolicSchemaWorkshop
from src.pipeline.stage import PipelineStage
from src.pipeline.tmp_stages.symb_table_rand import AddSymbolTableRand
from src.stage.stage_factory import match

METHODS: dict[str, list[type[PipelineStage]]] = {
    "abs": [
        AddSymbolTableRand,
        AddSymbolicSchemaWorkshop,
        AddSymbolicQuestionWorkshop,
    ],
    "hash": [
        AddSymbolTableHash,
        AddSymbolicSchemaWorkshop,
        AddSymbolicQuestionHash,
    ],
    "dp": [
        AddSymbolTableDp,
        AddSymbolicSchemaWorkshop,
        AddSymbolicQuestionDp,
    ],
    "fpe": [
        AddSymbolTableFpe,
        AddSymbolicSchemaWorkshop,
        AddSymbolicQuestionFpe,
    ],
}

Masking = match("masking", METHODS)
