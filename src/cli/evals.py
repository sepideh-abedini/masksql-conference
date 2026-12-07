import asyncio
import os

from loguru import logger

from src.cli.command import Command
from src.expr.batch_expr_runner import get_confs, run_all
from src.evaluations.collector import RunCollector
from src.evaluations.registry import FIGURES, TABLES

EVALS_DIR = os.environ.get("EVALS_DIR", "tmp/evals")


class Evals(Command):
    registry: dict[str, type]

    def __init__(self, name: str):
        super().__init__(None)
        self.name = name

    def run(self):
        if self.name not in self.registry:
            logger.error(f"Unknown name {self.name}, choose from {list(self.registry)}")
            return
        result_class = self.registry[self.name]
        result = result_class()
        confs = get_confs(result.config)
        asyncio.run(run_all(confs))
        collector = RunCollector()
        runs = collector.collect(confs)
        os.makedirs(EVALS_DIR, exist_ok=True)
        runs.to_csv(os.path.join(EVALS_DIR, f"{result.name}_runs.csv"), index=False)
        result.save(runs, EVALS_DIR)
        logger.info(f"Saved {result.name} to {EVALS_DIR}")


class TableEvals(Evals):
    registry = TABLES


class FigureEvals(Evals):
    registry = FIGURES
