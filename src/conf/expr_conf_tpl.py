import hashlib
import json
import os.path
from datetime import datetime, timezone
from itertools import product
from pathlib import Path
from typing import Any, Optional
from zoneinfo import ZoneInfo

import yaml
from pydantic import BaseModel, Field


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
    encryption: str = "mask"
    x: list[int]


class ExperimentConfig(StaticConf):
    idx: str
    x: int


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

    def instances(self) -> list[ExperimentConfig]:
        dynamic_values = self.dynamic.model_dump(exclude_defaults=True)

        keys = list(dynamic_values.keys())
        values = [dynamic_values[key] for key in keys]

        return [
            ExperimentConfig(
                idx=f"{self.idx}:{i}",
                **self.static.dict(),
                **dict(zip(keys, combo)),
            )
            for i, combo in enumerate(product(*values))
        ]


class ExperimentPlan(BaseModel):
    idx: str
    created: str = Field(
        default_factory=lambda: datetime.now(ZoneInfo("America/Toronto")).strftime("%Y-%m-%d %H:%M"))
    template: ExperimentConfigTemplate
    confs: list[ExperimentConfig]
