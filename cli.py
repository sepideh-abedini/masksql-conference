import argparse

from loguru import logger

from src.cli.env import Env

DEFAULT_CONFIG = "configs/full.yaml"


class Cli:
    def __init__(self):
        self.parser = argparse.ArgumentParser(prog="msql")
        self.parser.set_defaults(config=None, limit=None, start=None, force=False, quiet=False)
        self.commands = self.parser.add_subparsers(dest="command", required=True)
        self.add_run()
        self.add_one()
        self.add_smoke()
        self.add_dry_run()
        self.add_report()
        self.add_evals()
        self.commands.add_parser("cleanup", help="Flush Redis datapoints and remove tmp/")

    def add_command(self, name: str, help: str, config_required: bool) -> argparse.ArgumentParser:
        command = self.commands.add_parser(name, help=help)
        if config_required:
            command.add_argument("-c", "--config", required=True)
        else:
            command.add_argument("-c", "--config", default=DEFAULT_CONFIG)
        return command

    def add_run(self):
        command = self.add_command("run", "Run a config", config_required=False)
        command.add_argument("-l", "--limit", type=int, help="Number of questions")
        command.add_argument("-f", "--force", action="store_true", help="Ignore cached stages")

    def add_one(self):
        command = self.add_command("one", "Run a config on one question without cache", config_required=False)
        command.add_argument("-s", "--start", type=int, default=0, help="Question index")
        command.set_defaults(limit=1, force=True)

    def add_smoke(self):
        self.add_command("smoke", "Check services, files and model APIs", config_required=True)

    def add_dry_run(self):
        command = self.add_command("dry-run", "Show the experiment config and stages", config_required=True)
        command.add_argument("-l", "--limit", type=int, help="Number of questions")
        command.set_defaults(quiet=True)

    def add_report(self):
        self.add_command("report", "Show scores from the exported results of a run", config_required=False)

    def add_evals(self):
        evals = self.commands.add_parser("evals", help="Reproduce the paper tables and figures")
        kinds = evals.add_subparsers(dest="command", required=True)
        self.add_result(kinds, "table", "Reproduce a paper table and save it as CSV", "t4")
        self.add_result(kinds, "fig", "Reproduce a paper figure", "f1a")

    def add_result(self, kinds, name: str, help: str, example: str):
        command = kinds.add_parser(name, help=help)
        command.add_argument("config", metavar="name", help=f"Name in the paper, e.g. {example}")
        command.add_argument("-l", "--limit", type=int, help="Number of questions")
        command.add_argument("-f", "--force", action="store_true", help="Ignore cached stages")

    def parse(self) -> argparse.Namespace:
        return self.parser.parse_args()


def main():
    cli = Cli()
    args = cli.parse()
    Env.load(args.limit, args.start, args.force)
    from src.utils.log_utils import configure_logging

    if args.quiet:
        logger.remove()
    else:
        configure_logging()
    from src.cli.registry import COMMANDS

    command_class = COMMANDS[args.command]
    command = command_class(args.config)
    command.run()


if __name__ == "__main__":
    main()
