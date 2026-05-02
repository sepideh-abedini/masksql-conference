import hashlib
import json
from itertools import product
from pathlib import Path
from typing import Any, Optional

import yaml
from pydantic import BaseModel


class StaticConf(BaseModel):
    idx: Optional[str] = None
    pipe: str
    f1: str
    f2: str
    f3: str


class DynamicConf(BaseModel):
    x1: list[str] = []
    x2: list[str] = []
    x3: list[str] = []


class ExperimentConfig(StaticConf):
    x1: str
    x2: str
    x3: str

    @property
    def hash(self) -> str:
        data = json.dumps(self.model_dump(mode="json"), sort_keys=True, separators=(",", ":"))
        return hashlib.sha256(data.encode()).hexdigest()[:8]


class ExperimentConfigTemplate(BaseModel):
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
                **self.static.dict(),
                **dict(zip(keys, combo)),
            )
            for combo in product(*values)
        ]
