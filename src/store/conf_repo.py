from typing import List

import redis

from src.conf.expr_conf_tpl import ExperimentConfig, ExperimentPlan


class ConfigRepository:
    def __init__(self, host="localhost", port=6379):
        self.r = redis.Redis(host=host, port=port, db=0, decode_responses=True)
        self.r.config_set("appendonly", "yes")

    def create(self, plan: ExperimentPlan) -> str:
        self.r.set(plan.idx, plan.model_dump_json())
        return plan.idx

    def read(self, idx: str) -> ExperimentPlan | None:
        data = self.r.get(idx)
        if data is None:
            return None
        return ExperimentPlan.model_validate_json(data)

    def delete(self, idx: str) -> bool:
        return self.r.delete(idx) > 0
