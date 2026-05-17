from src.pipeline.pipes.covered.add_schema import AddSchema
from src.pipeline.pipes.experimental.add_filtered_schema import AddFilteredSchema
from src.pipeline.pipes.experimental.add_resd import AddResd
from src.pipeline.pipes.experimental.direct_gen_sql import DirectGenSql
from src.pipeline.pipes.experimental.rank_schema_resd import RankSchemaResd
from src.pipeline.pipes.experimental.rea import FullRelaxedExecAccV3
from src.pipeline.pipes.new.calc_exec_acc import CalcExecAcc
from src.pipeline.pipes.utils.snapshot import Snapshot

STAGES = [
    AddSchema,
    # AddResd,
    # RankSchemaResd,
    # AddFilteredSchema,
    DirectGenSql,
    CalcExecAcc,
    FullRelaxedExecAccV3,
    Snapshot
]
