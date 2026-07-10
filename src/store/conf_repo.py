from typing import List

import redis

from src.conf.expr_conf_tpl import ExperimentConfig, ExperimentPlan
from src.store.dp_repo import Datapoint


class ConfigRepository:
    def __init__(self, host="localhost", port=6379):
        self.r = redis.Redis(host=host, port=port, db=0, decode_responses=True)
        self.r.config_set("appendonly", "yes")

    def create(self, plan: ExperimentPlan) -> str:
        self.r.set(plan.tpl_idx, plan.model_dump_json())
        return plan.tpl_idx

    def read(self, idx: str) -> ExperimentPlan | None:
        data = self.r.get(idx)
        if data is None:
            return None
        return ExperimentPlan.model_validate_json(data)

    def get_dp_conf(self, dp: Datapoint) -> ExperimentConfig:
        plan = self.read(dp.idx.template_idx)
        for conf in plan.confs:
            if conf.idx.serialize_to_string() == dp.idx.conf().serialize_to_string():
                return conf
        raise RuntimeError(f"Datapoint {dp.idx} not found in the plan")

    def delete(self, idx: str) -> bool:
        return self.r.delete(idx) > 0
