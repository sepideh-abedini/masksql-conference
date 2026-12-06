import asyncio

from src.commands.command import Command
from src.expr.batch_expr_runner import PipeRunner


class Run(Command):
    def run(self):
        runner = PipeRunner(self.config)
        asyncio.run(runner.run())
