from src.pipeline.pipes.covered.detect_values import DetectValues
from src.pipeline.pipes.experimental.copy_field import copy_from_input
from src.pipeline.pipes.new.link_explicit_refs import LinkExplicitRefs
from src.pipeline.pipes.new.value_links import LinkValues
from src.pipeline.pipes.schema.link_schema import LinkSchema
from src.pipeline.stage import PipelineStage
from src.stage.stage_factory import ite

GOLD_LINKS: list[type[PipelineStage]] = [
    copy_from_input("gold_value_links", "value_links"),
    copy_from_input("gold_schema_links", "schema_links"),
]

MODEL_LINKS: list[type[PipelineStage]] = [
    DetectValues,
    LinkValues,
    LinkSchema,
    LinkExplicitRefs,
]

SchemaLinking = ite("gold", GOLD_LINKS, MODEL_LINKS)
