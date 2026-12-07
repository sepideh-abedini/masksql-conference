import asyncio
from argparse import ArgumentParser

from rich.console import Console

from src.cli.command import ConfigCommand
from src.cli.dry_run import DryRun
from src.expr.batch_expr_runner import get_confs, run_all


class Run(ConfigCommand):
    name = "run"
    help = "Run a config"

    @classmethod
    def add_arguments(cls, parser: ArgumentParser):
        cls.add_config(parser)
        parser.add_argument("-l", "--limit", type=int, help="Number of questions")
        parser.add_argument("-s", "--start", type=int, help="Index of the first question")
        parser.add_argument("-f", "--force", action="store_true", help="Ignore cached stages")

    def run(self):
        dry_run = DryRun(self.args)
        settings = dry_run.settings()
        Console().print(settings)
        confs = get_confs(self.config)
        asyncio.run(run_all(confs))

