from src.cli.cleanup import Cleanup
from src.cli.dry_run import DryRun
from src.cli.evals import FigureEvals, TableEvals
from src.cli.report import Report
from src.cli.run import Run
from src.cli.smoke import SmokeTest

COMMANDS = {
    "run": Run,
    "one": Run,
    "smoke": SmokeTest,
    "dry-run": DryRun,
    "report": Report,
    "table": TableEvals,
    "fig": FigureEvals,
    "cleanup": Cleanup,
}
