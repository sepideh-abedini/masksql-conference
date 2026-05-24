import hashlib
import json
import os.path
from datetime import datetime, timezone
from itertools import product
from pathlib import Path
from random import shuffle
from typing import Any, Optional
from zoneinfo import ZoneInfo

import yaml
from loguru import logger
from pydantic import BaseModel, Field

from src.store.dp_repo import Datapoint, DatapointRepository
from src.utils.json_utils import read_json

LIMIT = int(os.environ.get("LIMIT", "5"))


class ModelsConfig(BaseModel):
    linking: str
    sql_gen: str
    ultimate: str = "anthropic/claude-opus-4.7"


class StaticConf(BaseModel):
    pipe: str
    ds: str
    schema_options: int
    models: ModelsConfig
    direct: str | None = None
    domain_dir: str = "data/domain"
    epsilon: float | None = None
    beta: float | None = None
    gamma: float | None = None
    encryption: str = "mask"

    @property
    def questions_path(self):
        return os.path.join("data", self.ds, "questions.json")

    @property
    def tables_path(self):
        return os.path.join("data", self.ds, "tables.json")

    @property
    def schema_options_path(self):
        return os.path.join("data", self.ds, "extra", f"schemas_{self.schema_options}")

    @property
    def database_dir(self):
        return os.path.join("data", "databases")

    @property
    def resd_path(self):
        return os.path.join("data", self.ds, "extra", f"resd_output.json")

    @property
    def schema_links(self):
        return os.path.join("data", self.ds, "extra", f"schema_links.json")


class DynamicConf(BaseModel):
    x: list[int]


class ExperimentConfig(StaticConf):
    idx: str
    x: int
    dp_ids: list[str]


class ExperimentConfigTemplate(BaseModel):
    idx: str
    static: StaticConf
    dynamic: DynamicConf

    @staticmethod
    def read_yaml(path: str | Path) -> dict[str, Any]:
        with open(path, "r") as f:
            return yaml.safe_load(f) or {}

    @staticmethod
    def load(path: str | Path) -> "ExperimentConfigTemplate":
        data = ExperimentConfigTemplate.read_yaml(path)
        return ExperimentConfigTemplate.model_validate(data)

    def filter_dps(self, data: list[Datapoint]) -> list[Datapoint]:
        # bad_ids = set(read_json("bad_ids.json"))
        # data = list(filter(lambda x: (x.input.idx if isinstance(x, Datapoint) else x['idx']) in bad_ids, data))
        data = data[:LIMIT]
        return data

    def read_data(self, dp_repo: DatapointRepository, conf_idx) -> list[Datapoint]:
        data = read_json(self.static.questions_path)
        data = self.filter_dps(data)
        shuffle(data)
        dps = []
        for i, d in enumerate(data):
            dp = Datapoint(order=i, eid=conf_idx, did=d['idx'], input=d, state=dict())
            dps.append(dp)
            dp_repo.create(dp)
        logger.info(f"Datapoints initialized for {conf_idx}: {len(data)}")
        return dps

    def instances(self, dp_repo: DatapointRepository) -> list[ExperimentConfig]:
        dynamic_values = self.dynamic.model_dump(exclude_defaults=True)

        keys = list(dynamic_values.keys())
        values = [dynamic_values[key] for key in keys]

        confs = []
        for i, combo in enumerate(product(*values)):
            conf_idx = f"{self.idx}:{i}"
            dps = self.read_data(dp_repo, conf_idx)
            dp_ids = list(map(lambda x: x.idx, dps))
            conf = ExperimentConfig(
                idx=conf_idx,
                **self.static.dict(),
                **dict(zip(keys, combo)),
                dp_ids=dp_ids
            )
            confs.append(conf)

        return confs


class ExperimentPlan(BaseModel):
    idx: str
    created: str = Field(
        default_factory=lambda: datetime.now(ZoneInfo("America/Toronto")).strftime("%Y-%m-%d %H:%M"))
    template: ExperimentConfigTemplate
    confs: list[ExperimentConfig]
