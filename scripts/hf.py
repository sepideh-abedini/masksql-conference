import argparse
from pathlib import Path

from dotenv import load_dotenv
from huggingface_hub import HfApi, snapshot_download

REPO_NAME = "masksql-bench"
DATA_DIR = "data"
PATTERNS = ["ds1/**", "ds2/**", "mini/**", "databases/**", "all_tables.json"]


class HubData:
    def __init__(self, repo_name: str, data_dir: str):
        self.api = HfApi()
        user = self.api.whoami()
        self.repo_id = f"{user['name']}/{repo_name}"
        self.url = f"https://huggingface.co/datasets/{self.repo_id}"
        self.data_dir = data_dir

    def existing(self) -> list[Path]:
        paths = [Path(self.data_dir, p.removesuffix("/**")) for p in PATTERNS]
        return [p for p in paths if p.exists()]

    def download(self, force: bool):
        found = self.existing()
        if found and not force:
            names = ", ".join(map(str, found))
            raise FileExistsError(f"{names} already exist, use -f to overwrite")
        print(self.url)
        snapshot_download(
            repo_id=self.repo_id,
            repo_type="dataset",
            local_dir=self.data_dir,
            allow_patterns=PATTERNS,
            force_download=force,
        )

    def upload(self, force: bool):
        self.api.create_repo(self.repo_id, repo_type="dataset", private=True, exist_ok=True)
        stale = PATTERNS if force else None
        self.api.upload_folder(
            repo_id=self.repo_id,
            repo_type="dataset",
            folder_path=self.data_dir,
            allow_patterns=PATTERNS,
            delete_patterns=stale,
            commit_message="Upload DS1, DS2, mini and databases",
        )
        print(self.url)


def main():
    load_dotenv()
    parser = argparse.ArgumentParser()
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("-d", "--download", action="store_true")
    action.add_argument("-u", "--upload", action="store_true")
    parser.add_argument("-f", "--force", action="store_true")
    args = parser.parse_args()

    hub = HubData(REPO_NAME, DATA_DIR)
    if args.download:
        hub.download(args.force)
    else:
        hub.upload(args.force)


if __name__ == "__main__":
    main()
