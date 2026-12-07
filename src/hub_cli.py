from argparse import ArgumentParser


class HubCli:
    def __init__(self, hub_class: type, folder: str, repo_env: str):
        self.hub_class = hub_class
        self.folder = folder
        self.repo_env = repo_env

    def parser(self) -> ArgumentParser:
        parser = ArgumentParser()
        options = ArgumentParser(add_help=False)
        options.add_argument("-i", "--repo-id", help=f"Hugging Face repo id, overrides {self.repo_env}")
        options.add_argument("-d", "--dir", default=self.folder, help="Local directory to download into or upload from")
        options.add_argument("-f", "--force", action="store_true")
        commands = parser.add_subparsers(dest="command", required=True)
        commands.add_parser("download", parents=[options])
        upload = commands.add_parser("upload", parents=[options])
        upload.add_argument("--public", action="store_true", help="Make the repo public")
        return parser

    def run(self):
        parser = self.parser()
        args = parser.parse_args()
        hub = self.hub_class(args.dir, args.repo_id)
        if args.command == "download":
            hub.download(args.force)
        else:
            hub.upload(args.force, args.public)
