import argparse
import sys

from loguru import logger

from src.cli.registry import COMMANDS, EVALS
from src.env import env
from src.utils.log_utils import configure_logging, log_run_info


class Cli:
    def __init__(self, commands: list[type], evals: list[type]):
        self.parser = argparse.ArgumentParser(prog="msql")
        self.parser.set_defaults(limit=None, start=None, force=False)
        subparsers = self.parser.add_subparsers(dest="command", required=True)
        for command in commands:
            self.add(subparsers, command)
        group = subparsers.add_parser("evals", help="Reproduce the paper tables and figures")
        kinds = group.add_subparsers(dest="kind", required=True)
        for command in evals:
            self.add(kinds, command)

    @staticmethod
    def add(subparsers, command: type):
        parser = subparsers.add_parser(command.name, help=command.help)
        command.add_arguments(parser)
        parser.set_defaults(command_class=command)

    def parse(self) -> argparse.Namespace:
        return self.parser.parse_args()


def main():
    cli = Cli(COMMANDS, EVALS)
    args = cli.parse()
    env.select(args.limit, args.start, args.force)
    configure_logging()
    log_run_info()
    command_class = args.command_class
    try:
        command = command_class(args)
        command.run()
    except Exception:
        logger.exception(f"Command {args.command} failed")
        sys.exit(1)


if __name__ == "__main__":
    main()
