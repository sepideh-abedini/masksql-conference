from abc import ABC, abstractmethod

from src.conf.expr_conf_tpl import ExperimentConfigTemplate


class Command(ABC):
    def __init__(self, config: str | None):
        self.config = config

    def template(self) -> ExperimentConfigTemplate:
        return ExperimentConfigTemplate.load(self.config)

    @abstractmethod
    def run(self):
        pass
