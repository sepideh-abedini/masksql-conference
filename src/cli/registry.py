from src.cli.cleanup import Cleanup
from src.cli.download import Download
from src.cli.dry_run import DryRun
from src.cli.evals import FigureEvals, TableEvals
from src.cli.report import Report
from src.cli.one import One
from src.cli.run import Run
from src.cli.smoke import SmokeTest

COMMANDS = [Run, One, SmokeTest, DryRun, Report, Download, Cleanup]
EVALS = [TableEvals, FigureEvals]
