from src.pipeline.pipes.experimental.add_filtered_schema import AddFilteredSchema
from src.pipeline.pipes.experimental.add_resd import AddResd
from src.pipeline.pipes.experimental.copy_field import copy_from_state
from src.pipeline.pipes.experimental.copy_schema_links_from_input import CopySchemaLinksFromGold
from src.pipeline.pipes.experimental.rank_schema_resd import RankSchemaResd
from src.pipeline.pipes.new.add_symb_schema import AddSymbolicSchema
from src.pipeline.pipes.new.det_mask import AddSymbolicQuestion
from src.pipeline.pipes.new.find_db_id_slm import FindDbIdSlm
from src.pipeline.pipes.new.link_db_id import LinkDbId
from src.pipeline.pipes.new.scramble_question import ScrambleLinks
from src.pipeline.pipes.new.symb_table import AddSymbolTable
from src.pipeline.pipes.utils.print_datapoint import PrintDatapoint
from src.pipeline.pipes.utils.snapshot import Snapshot

STAGES = [
    AddResd,
    RankSchemaResd,
    AddFilteredSchema,
    CopySchemaLinksFromGold,
    LinkDbId,
    copy_from_state('db_schema', 'padded_db_schema'),
    AddSymbolTable,
    AddSymbolicSchema,
    AddSymbolicQuestion,
    FindDbIdSlm,
    ScrambleLinks,
    PrintDatapoint,
    # Snapshot
]
