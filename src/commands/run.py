import asyncio

from rich.console import Console

from src.commands.command import Command
from src.commands.dry_run import DryRun
from src.expr.batch_expr_runner import PipeRunner


class Run(Command):
    def run(self):
        runner = PipeRunner(self.config)
        asyncio.run(runner.run())
        dry_run = DryRun(self.config)
        settings = dry_run.settings()
        Console().print(settings)
