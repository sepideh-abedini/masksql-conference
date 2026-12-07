import os.path
from datetime import datetime
from itertools import product
from pathlib import Path
from random import shuffle
from typing import Any, Literal
from zoneinfo import ZoneInfo

import yaml
from loguru import logger
from pydantic import BaseModel, ConfigDict
from pydantic import Field

from src.env import env
from src.store.conf_idx import ConfigIdx, TemplateIdx
from src.store.dp_idx import DatapointIdx
from src.store.dp_repo_new import DatapointRepositoryNew, Datapoint
from src.utils.json_utils import read_json



class ModelsConfig(BaseModel):
    linking: str
    schema_linking: str
    sql_gen: str
    repair: str = Field(default_factory=lambda data: data["linking"])
    attack: str = Field(default_factory=lambda data: data["sql_gen"])
    ultimate: str = "anthropic/claude-opus-4.7"


class DpConfig(BaseModel):
    epsilon: float
    gamma: float


class StaticConf(BaseModel):
    pipe: str
    ds: str
    data_dir: str = "data"
    database_dir: str
    schema_options: int
    models: ModelsConfig
    direct: str | None = None
    domain_dir: str = "data/domain"
    epsilon: float | None = None
    beta: float | None = None
    gamma: float | None = None
    batch_size: int = 1
    report: bool = True
    seed: int = 458
    masking: Literal["abs", "hash", "dp", "fpe"] = "abs"
    gold: bool = False
    pad: bool = True
    attacks: bool = True
    schema_options_limit: int = 64
    metrics: list[str] | None = None

    @property
    def questions_path(self):
        return os.path.join(self.data_dir, self.ds, "questions.json")

    @property
    def tables_path(self):
        return os.path.join(self.data_dir, self.ds, "tables.json")

    @property
    def all_tables_path(self):
        return os.path.join("data", "all_tables.json")

    @property
    def schema_options_path(self):
        return os.path.join(self.data_dir, self.ds, "extra", f"schemas_{self.schema_options}")

    @property
    def resd_path(self):
        return os.path.join(self.data_dir, self.ds, "extra", f"resd_output.json")

    @property
    def schema_links(self):
        return os.path.join(self.data_dir, self.ds, "extra", f"schema_links.json")

    @property
    def tables_vocab_path(self):
        return os.path.join(self.data_dir, self.ds, "extra", "vocab", "tables.json")

    @property
    def columns_vocab_path(self):
        return os.path.join(self.data_dir, self.ds, "extra", "vocab", "columns.json")

    @property
    def literals_vocab_path(self):
        return os.path.join(self.data_dir, self.ds, "extra", "vocab", "literals.json")


class GridConf(BaseModel):
    model_config = ConfigDict(extra="allow")
    x: list[int] = [0]


class ExperimentConfig(StaticConf):
    idx: ConfigIdx
    x: int
    dp_ids: list[DatapointIdx]


class ExperimentConfigTemplate(BaseModel):
    idx: TemplateIdx
    static: StaticConf
    variants: list[dict[str, Any]] = [{}]
    grid: GridConf = GridConf()

    @staticmethod
    def read_yaml(path: str | Path) -> dict[str, Any]:
        with open(path, "r") as f:
            return yaml.safe_load(f) or {}

    @staticmethod
    def load(path: str | Path) -> "ExperimentConfigTemplate":
        data = ExperimentConfigTemplate.read_yaml(path)
        return ExperimentConfigTemplate.model_validate(data)

    def filter_dps(self, data: list[Datapoint]) -> list[Datapoint]:
        if env.filter_dps:
            logger.info("Filtering bad datapoints")
            bad_ids = set(read_json("bad_ids.json"))
            data = list(filter(lambda x: x['idx'] in bad_ids, data))
        else:
            start = env.start
            limit = env.limit
            logger.info(f"Limiting datapoints [{len(data)}] to: {start}:{start + limit}")
            data = data[start:start + limit]
        return data

    def read_data(self, static: StaticConf, dp_repo: DatapointRepositoryNew, template_idx: str, index: int) -> list[Datapoint]:
        data = read_json(static.questions_path)
        data = self.filter_dps(data)
        shuffle(data)
        dps = []
        for i, d in enumerate(data):
            dp = Datapoint(
                idx=DatapointIdx(template_idx=template_idx, index=index, input_idx=d['idx']), order=i,
                input=d, state=dict())
            dps.append(dp)
            dp_repo.create(dp)
        logger.info(f"Datapoints initialized for {template_idx}: {static.questions_path} {len(data)}")
        return dps

    def instances(self, dp_repo: DatapointRepositoryNew) -> list[ExperimentConfig]:
        fields = self.grid.model_dump()
        keys = list(fields.keys())
        values = [fields[key] for key in keys]

        combos = product(self.variants, product(*values))
        confs = []
        for i, (variant, combo) in enumerate(combos):
            data = self.static.model_dump()
            data.update(variant)
            data.update(zip(keys, combo))
            static = StaticConf.model_validate(data)
            dps = self.read_data(static, dp_repo, self.idx, i)
            dp_ids = [d.idx for d in dps]
            conf = ExperimentConfig(idx=ConfigIdx(template_idx=self.idx, index=i), dp_ids=dp_ids, **data)
            confs.append(conf)

        return confs


class ExperimentPlan(BaseModel):
    tpl_idx: TemplateIdx
    created: str = Field(
        default_factory=lambda: datetime.now(ZoneInfo("America/Toronto")).strftime("%Y-%m-%d %H:%M"))
    template: ExperimentConfigTemplate
    confs: list[ExperimentConfig]
