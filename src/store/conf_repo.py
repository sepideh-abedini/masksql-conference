from typing import List

import redis

from src.conf.expr_conf_tpl import ExperimentConfig


class ConfigRepository:
    def __init__(self, host="localhost", port=6379):
        self.r = redis.Redis(host=host, port=port, db=0, decode_responses=True)
        self.r.config_set("appendonly", "yes")

    def create(self, cfg: ExperimentConfig) -> str:
        h = cfg.hash
        self.r.set(cfg.hash, cfg.model_dump_json())
        return h

    def exists(self, cfg: ExperimentConfig) -> bool:
        data = self.r.get(cfg.hash)
        return data is not None

    def delete(self, cfg: ExperimentConfig) -> bool:
        return self.r.delete(cfg.hash) > 0

    def list(self) -> List[ExperimentConfig]:
        keys = self.r.keys("experiment_config:*")
        return [
            ExperimentConfig.model_validate_json(self.r.get(k))
            for k in keys if self.r.get(k)
        ]
