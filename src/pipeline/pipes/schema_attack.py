from src.pipeline.pipes.experimental.add_filtered_schema import AddFilteredSchema
from src.pipeline.pipes.experimental.add_resd import AddResd
from src.pipeline.pipes.experimental.rank_schema_resd import RankSchemaResd
from src.pipeline.pipes.utils.simple_prompt_stage import prompt_step

STAGES = [
    AddResd,
    RankSchemaResd,
    AddFilteredSchema,
    prompt_step("free_text", lambda x: "Say hello!")
]
