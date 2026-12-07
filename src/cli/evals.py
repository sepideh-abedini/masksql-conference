import asyncio
import os
from argparse import ArgumentParser, Namespace

from loguru import logger

from src.cli.command import Command
from src.env import env
from src.expr.batch_expr_runner import get_confs, run_all
from src.evaluations.collector import RunCollector
from src.evaluations.registry import FIGURES, TABLES


class Evals(Command):
    registry: dict[str, type]
    example: str

    def __init__(self, args: Namespace):
        super().__init__(args)
        self.result = args.result

    @classmethod
    def add_arguments(cls, parser: ArgumentParser):
        parser.add_argument("result", metavar="name", help=f"Name in the paper, e.g. {cls.example}")
        parser.add_argument("-l", "--limit", type=int, help="Number of questions")
        parser.add_argument("-s", "--start", type=int, help="Index of the first question")
        parser.add_argument("-f", "--force", action="store_true", help="Ignore cached stages")

    def run(self):
        if self.result not in self.registry:
            logger.error(f"Unknown name {self.result}, choose from {list(self.registry)}")
            return
        result_class = self.registry[self.result]
        result = result_class()
        confs = get_confs(result.config)
        asyncio.run(run_all(confs))
        collector = RunCollector()
        runs = collector.collect(confs)
        os.makedirs(env.evals_dir, exist_ok=True)
        runs.to_csv(os.path.join(env.evals_dir, f"{result.name}_runs.csv"), index=False)
        result.save(runs, env.evals_dir)
        logger.info(f"Saved {result.name} to {env.evals_dir}")


class TableEvals(Evals):
    name = "table"
    help = "Reproduce a paper table and save it as CSV"
    example = "t4"
    registry = TABLES


class FigureEvals(Evals):
    name = "fig"
    help = "Reproduce a paper figure"
    example = "f1a"
    registry = FIGURES
