import importlib
from typing import Type

from loguru import logger

from src.conf.expr_conf_tpl import ExperimentConfig
from src.pipeline.pipeline import BatchPipeline
from src.pipeline.pipeline_bak import Pipeline
from src.pipeline.stage import PipelineStage
from src.stage.stage_factory import StageFactory


class PipelineFactory:
    def __init__(self):
        pass

    def get_stages(self, pipe_name: str) -> list[Type[PipelineStage | StageFactory]]:
        pipe_module = "src.pipeline.pipes"
        try:
            module = importlib.import_module(f"{pipe_module}.{pipe_name}")
            return getattr(module, "STAGES")
        except ModuleNotFoundError as e:
            logger.error(e)
            raise Exception(f"Pipeline not found: {pipe_name} inside {pipe_module}:\n{e}")

    def get_pipeline(self, conf: ExperimentConfig) -> BatchPipeline:
        stages_classes = self.get_stages(conf.pipe)
        stages = []
        for stage_class in stages_classes:
            stage_obj = stage_class(conf)
            if isinstance(stage_obj, PipelineStage):
                stages.append(stage_obj)
            elif isinstance(stage_obj, StageFactory):
                stages.extend(stage_obj.create())
            else:
                raise Exception(f"Invalid type in the pipeline stages: {stage_class}")

        pipe = BatchPipeline(conf, stages)
        for i, stage in enumerate(pipe.stages):
            stage_num = i + 1
            logger.info(f"[{conf.idx}] \t{stage_num}: {stage.name}")
        pipe.validate()
        return pipe
