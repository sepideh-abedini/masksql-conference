from argparse import ArgumentParser, Namespace

from loguru import logger

from src.cli.command import Command
from src.hub import HubData, HubEmbedder, HubModel

TARGETS = {
    "all": [HubData, HubModel, HubEmbedder],
    "data": [HubData],
    "resd": [HubModel],
    "embedder": [HubEmbedder],
}


class Download(Command):
    name = "download"
    help = "Download the datasets, the RESD model and the embedding model"

    def __init__(self, args: Namespace):
        super().__init__(args)
        self.target = args.target

    @classmethod
    def add_arguments(cls, parser: ArgumentParser):
        parser.add_argument("target", nargs="?", default="all", choices=list(TARGETS))

    def run(self):
        for hub_class in TARGETS[self.target]:
            hub = hub_class()
            try:
                hub.download(force=False)
            except FileExistsError as error:
                logger.warning(f"{error}, skipping")
