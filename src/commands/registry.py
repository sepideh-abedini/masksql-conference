from src.commands.cleanup import Cleanup
from src.commands.dry_run import DryRun
from src.commands.run import Run
from src.commands.smoke import SmokeTest

COMMANDS = {
    "run": Run,
    "one": Run,
    "smoke": SmokeTest,
    "dry-run": DryRun,
    "cleanup": Cleanup,
}
