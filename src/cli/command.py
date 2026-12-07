from abc import ABC, abstractmethod
from argparse import ArgumentParser, Namespace

from src.conf.expr_conf_tpl import ExperimentConfigTemplate

DEFAULT_CONFIG = "configs/masksql.yaml"


class Command(ABC):
    name: str
    help: str

    def __init__(self, args: Namespace):
        self.args = args

    @classmethod
    def add_arguments(cls, parser: ArgumentParser):
        pass

    @abstractmethod
    def run(self):
        pass


class ConfigCommand(Command):
    config_required = False

    def __init__(self, args: Namespace):
        super().__init__(args)
        self.config = args.config

    @classmethod
    def add_config(cls, parser: ArgumentParser):
        if cls.config_required:
            parser.add_argument("-c", "--config", required=True)
        else:
            parser.add_argument("-c", "--config", default=DEFAULT_CONFIG)

    @classmethod
    def add_arguments(cls, parser: ArgumentParser):
        cls.add_config(parser)

    def template(self) -> ExperimentConfigTemplate:
        return ExperimentConfigTemplate.load(self.config)
