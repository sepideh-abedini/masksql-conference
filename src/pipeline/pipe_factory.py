import importlib

from src.conf.expr_conf_tpl import ExperimentConfig
from src.pipeline.pipeline import Pipeline


class PipelineFactory:
    def __init__(self):
        pass

    def get_stages(self, pipe_name: str):
        pipe_module = "src.pipeline.pipes"
        try:
            module = importlib.import_module(f"{pipe_module}.{pipe_name}")
            return getattr(module, "STAGES")
        except ModuleNotFoundError as e:
            raise Exception(f"Pipeline not found: {pipe_name} inside {pipe_module}")

    def get_pipeline(self, conf: ExperimentConfig):
        stages = self.get_stages(conf.pipe)
        return Pipeline(conf, stages)
