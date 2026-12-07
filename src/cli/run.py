import asyncio

from rich.console import Console

from src.cli.command import Command
from src.cli.dry_run import DryRun
from src.expr.batch_expr_runner import get_confs, run_all


class Run(Command):
    def run(self):
        confs = get_confs(self.config)
        asyncio.run(run_all(confs))
        dry_run = DryRun(self.config)
        settings = dry_run.settings()
        Console().print(settings)
