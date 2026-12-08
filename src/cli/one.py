import asyncio
import hashlib
import json
import shutil
import sqlite3
import sys
from argparse import ArgumentParser
from pathlib import Path

import pandas as pd
from rich.console import Console
from rich.table import Table

from src.cli.command import ConfigCommand
from src.conf.expr_conf_tpl import GridConf, StaticConf
from src.expr.batch_expr_runner import PipeRunner
from src.scores.metrics import get_metrics
from src.store.dp_repo_new import Datapoint, DatapointRepositoryNew
from src.utils.json_utils import read_json, write_json
from src.utils.str_utils import remove_sql_brackets

ONE_DIR = Path(".cache/tmp/one")
MAX_ROWS = 20


class OneDataset:
    def __init__(self, static: StaticConf, question: dict):
        self.static = static
        self.question = question

    def has_db(self, tables: Path) -> bool:
        if not tables.exists():
            return False
        db_ids = {t["db_id"] for t in read_json(str(tables))}
        return self.question["db_id"] in db_ids

    def find_ds(self) -> Path:
        configured = Path(self.static.ds)
        root = configured.parent
        siblings = sorted(p for p in root.iterdir() if p.is_dir())
        for ds in [configured, *siblings]:
            if self.has_db(ds / "tables.json"):
                return ds
        raise ValueError(f"Database {self.question['db_id']} not found in {root}")

    def create(self) -> StaticConf:
        source = self.find_ds()
        target = ONE_DIR / source.name
        shutil.rmtree(ONE_DIR, ignore_errors=True)
        (target / "extra").mkdir(parents=True)
        write_json(str(target / "questions.json"), [self.question])
        shutil.copy(source / "tables.json", target / "tables.json")
        for path in (source / "extra").iterdir():
            if path.is_dir():
                (target / "extra" / path.name).symlink_to(path.resolve())
        update = {"ds": str(target), "report": False}
        return self.static.model_copy(update=update)


class One(ConfigCommand):
    name = "one"
    help = "Run a config on one question read from stdin as {\"question\": ..., \"db_id\": ...}"

    @classmethod
    def add_arguments(cls, parser: ArgumentParser):
        cls.add_config(parser)
        parser.set_defaults(limit=1, start=0, force=True)

    @staticmethod
    def read_question() -> dict:
        question = json.load(sys.stdin)
        key = f"{question['db_id']}:{question['question']}"
        digest = hashlib.sha1(key.encode()).hexdigest()
        return {"idx": f"one_{digest[:8]}", "query": "", **question}

    def run(self):
        template = self.template()
        question = self.read_question()
        dataset = OneDataset(template.static, question)
        template.static = dataset.create()
        template.idx = f"{template.idx}-one"
        template.variants = [{}]
        template.grid = GridConf()
        confs = template.instances(DatapointRepositoryNew())
        runner = PipeRunner(confs[0])
        asyncio.run(runner.run())
        self.show(runner)

    def show(self, runner: PipeRunner):
        repo = DatapointRepositoryNew()
        last = len(runner.pipe.stages) - 1
        dps = repo.read_ids(runner.conf.dp_ids, last)
        dp = dps[0]
        console = Console()
        console.print(self.summary(dp))
        console.print(self.result(dp, runner.conf.database_dir))
        console.print(self.scores(dp, runner.conf.metrics))

    @staticmethod
    def summary(dp: Datapoint) -> Table:
        table = Table(title="Input", show_header=False)
        table.add_row("Database", dp.input.db_id)
        table.add_row("Question", dp.input.question)
        if dp.state.symbolic_question:
            table.add_row("Masked question", remove_sql_brackets(dp.state.symbolic_question))
        table.add_row("SQL", remove_sql_brackets(dp.state.pred_sql))
        return table

    @staticmethod
    def result(dp: Datapoint, database_dir: str) -> Table | str:
        path = Path(database_dir, dp.input.db_id, f"{dp.input.db_id}.sqlite")
        connection = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
        try:
            frame = pd.read_sql_query(dp.state.pred_sql, connection)
        except Exception as e:
            return f"[red]SQL error:[/red] {e}"
        finally:
            connection.close()
        table = Table(title=f"Result: {len(frame)} rows")
        for column in frame.columns:
            table.add_column(str(column))
        rows = frame.head(MAX_ROWS)
        for row in rows.itertuples(index=False):
            cells = [str(v) for v in row]
            table.add_row(*cells)
        return table

    @staticmethod
    def scores(dp: Datapoint, names: list[str] | None) -> Table:
        table = Table(title="Scores")
        table.add_column("Metric")
        table.add_column("Score")
        for metric in get_metrics(names):
            if metric.gold:
                continue
            score = metric.calc(dp)
            text = "NA" if pd.isna(score) else f"{score:.2f}"
            table.add_row(metric.name, text)
        return table
