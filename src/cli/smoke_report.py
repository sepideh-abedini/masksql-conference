from loguru import logger
from rich.console import Console
from rich.table import Table


class SmokeReport:
    def __init__(self):
        self.failed = False
        self.table = Table(title="Smoke test")
        self.table.add_column("Check", no_wrap=True)
        self.table.add_column("Status")

    def add(self, name: str, ok: bool, detail: str):
        if ok:
            logger.success(f"{name}: {detail}")
            self.table.add_row(name, "[green]PASS[/green]")
        else:
            logger.error(f"{name}: {detail}")
            self.table.add_row(name, "[red]FAIL[/red]")
            self.failed = True

    def show(self):
        logger.complete()
        console = Console()
        console.print(self.table)
