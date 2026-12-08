import sys

from pydantic import AliasChoices, Field, ValidationError
from pydantic_settings import BaseSettings, SettingsConfigDict


class Env(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_ignore_empty=True, extra="ignore")

    limit: int = sys.maxsize
    start: int = 0
    override_stage: int = sys.maxsize
    filter_dps: bool = False
    max_conc: int = 10
    datapoint_db: int = 5
    exports_dir: str = ".cache/exports"
    evals_dir: str = ".cache/tmp/evals"
    log_level: str = "INFO"
    pipe_logs: bool = False
    prompt_logs: bool = False
    openai_api_key: str = Field(validation_alias=AliasChoices("openai_api_key", "litellm_master_key"))
    openai_base_url: str = "http://localhost:4000/v1"
    openai_timeout: int = 60
    max_completion_tokens: int = 5000
    vlm_arch: str | None = None
    resd_device: str = "cpu"
    hf_token: str | None = None
    dataset_repo_id: str = "sepideh-abedini/masksql-bench"
    resd_repo_id: str = "sepideh-abedini/resd-classifier"

    def select(self, limit: int | None, start: int | None, force: bool):
        if limit is not None:
            self.limit = limit
        if start is not None:
            self.start = start
        if force:
            self.override_stage = 0

    @classmethod
    def load(cls) -> "Env":
        try:
            return cls()
        except ValidationError as e:
            print("Error: invalid .env file")
            for error in e.errors():
                name = str(error["loc"][0]).upper()
                print(f"{name} in .env: {error['msg']}", file=sys.stderr)
            sys.exit(1)


env = Env.load()
