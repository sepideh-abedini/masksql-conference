from pathlib import Path

from huggingface_hub import HfApi, snapshot_download
from loguru import logger
from tqdm import tqdm

from src.env import env

DATA_DIR = "data"
MODEL_DIR = ".cache/resd/text2sql_schema_item_classifier"
EMBEDDER_ID = "sentence-transformers/all-mpnet-base-v2"
EMBEDDER_PATTERNS = ["*.json", "vocab.txt", "model.safetensors"]
PATTERNS = ["ds1/**", "ds2/**", "mini/**", "mini_20/**", "databases/**", "all_tables.json"]


class HubData:
    def __init__(self, folder: str = DATA_DIR, repo_id: str | None = None):
        self.api = HfApi(token=env.hf_token)
        self.repo_id = repo_id or env.dataset_repo_id
        self.url = f"https://huggingface.co/datasets/{self.repo_id}"
        self.folder = folder

    def existing(self) -> list[Path]:
        paths = [Path(self.folder, p.removesuffix("/**")) for p in PATTERNS]
        return [p for p in paths if p.exists()]

    def download(self, force: bool):
        found = self.existing()
        if found and not force:
            names = ", ".join(map(str, found))
            raise FileExistsError(f"{names} already exist")
        names = [p.removesuffix("/**") for p in PATTERNS]
        logger.info(f"Downloading datasets {', '.join(names)} from {self.url} into {self.folder}/")
        path = snapshot_download(
            repo_id=self.repo_id,
            repo_type="dataset",
            local_dir=self.folder,
            allow_patterns=PATTERNS,
            force_download=force,
            token=env.hf_token,
            tqdm_class=tqdm,
        )
        logger.info(f"Datasets saved in {self.folder}/")
        logger.debug(f"Dataset snapshot path: {path}")

    def upload(self, force: bool, public: bool):
        self.api.create_repo(self.repo_id, repo_type="dataset", exist_ok=True)
        self.api.update_repo_settings(self.repo_id, repo_type="dataset", private=not public)
        stale = PATTERNS if force else None
        self.api.upload_folder(
            repo_id=self.repo_id,
            repo_type="dataset",
            folder_path=self.folder,
            allow_patterns=PATTERNS,
            delete_patterns=stale,
            commit_message="Upload DS1, DS2, mini and databases",
        )
        print(self.url)


class HubModel:
    def __init__(self, folder: str = MODEL_DIR, repo_id: str | None = None):
        self.api = HfApi(token=env.hf_token)
        self.repo_id = repo_id or env.resd_repo_id
        self.url = f"https://huggingface.co/{self.repo_id}"
        self.folder = Path(folder)

    def download(self, force: bool):
        if self.folder.exists() and not force:
            raise FileExistsError(f"{self.folder} already exists")
        logger.info(f"Downloading RESD model from {self.url} into {self.folder}/")
        path = snapshot_download(repo_id=self.repo_id, local_dir=self.folder, force_download=force, token=env.hf_token, tqdm_class=tqdm)
        logger.info(f"RESD model saved in {self.folder}/")
        logger.debug(f"RESD snapshot path: {path}")

    def upload(self, force: bool, public: bool):
        self.api.create_repo(self.repo_id, exist_ok=True)
        self.api.update_repo_settings(self.repo_id, private=not public)
        self.api.upload_folder(
            repo_id=self.repo_id,
            folder_path=self.folder,
            commit_message="Upload RESDSQL schema item classifier",
        )
        print(self.url)


class HubEmbedder:
    def __init__(self, repo_id: str = EMBEDDER_ID):
        self.repo_id = repo_id

    def download(self, force: bool):
        logger.info(f"Downloading embedding model {self.repo_id}")
        path = snapshot_download(
            repo_id=self.repo_id,
            allow_patterns=EMBEDDER_PATTERNS,
            force_download=force,
            tqdm_class=tqdm,
        )
        logger.debug(f"Embedding model saved in {path}")
