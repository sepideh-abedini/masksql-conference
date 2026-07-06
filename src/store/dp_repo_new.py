from typing import Literal

import redis
from natsort import natsorted
from pydantic import BaseModel, computed_field

from src.store.dp_idx import InputDataIdx, DatapointIdx
from src.store.state import State
from src.utils.time_utils import timed_sync
import os, sys

OVERRIDE_STAGE = int(os.environ.get('OVERRIDE_STAGE', sys.maxsize))


class InputData(BaseModel):
    idx: InputDataIdx
    db_id: str
    question: str
    evidence: str = ""
    gold_schema_links: dict[str, str | list[str]] = {}
    gold_value_links: dict[str, str | list[str]] = {}
    query: str


class Datapoint(BaseModel):
    idx: DatapointIdx
    order: int
    stage: int = 0
    input: InputData
    state: State = State()

    @property
    def redis_key(self):
        return f"{self.idx.serialize_to_string()}:{self.stage}"

    def __lt__(self, other):
        return self.stage < other.stage


class DatapointRepositoryNew:
    def __init__(self, host="localhost", port=6379):
        self.r = redis.Redis(host=host, port=port, db=1, decode_responses=True)
        self.r.config_set("appendonly", "yes")

    def create(self, obj: Datapoint) -> bool:
        return bool(
            self.r.set(
                obj.redis_key,
                obj.model_dump_json()
            )
        )

    def read_key(self, key: str) -> Datapoint | None:
        payload = self.r.get(key)
        if payload is None:
            return None
        return Datapoint.model_validate_json(payload)

    def read(self, idx: str, stage) -> Datapoint | None:
        payload = self.r.get(f"{idx}:{stage}")
        if payload is None:
            return None
        return Datapoint.model_validate_json(payload)

    def read_latest(self, idx: str, override_stage: int = OVERRIDE_STAGE) -> Datapoint | None:
        keys = self.r.keys(f"{idx}:*")
        last_key = natsorted(keys)[-1]
        payload = self.r.get(last_key)
        if payload is None:
            return None
        dp = Datapoint.model_validate_json(payload)
        if dp.stage < override_stage:
            return dp
        payload = self.r.get(f"{idx}:{override_stage}")
        dp = Datapoint.model_validate_json(payload)
        return dp

    def list_expr_dps(self, eid: str, stage: int) -> list[Datapoint]:
        keys = self.r.keys(f"{eid}:*:{stage}")
        dps = []
        for key in keys:
            data = self.r.get(key)
            if data is None:
                continue
            dps.append(Datapoint.model_validate_json(data))
        return dps

    def upsert(self, obj: Datapoint) -> bool:
        res = self.r.set(obj.redis_key, obj.model_dump_json())
        return True

    def delete(self, idx: str) -> bool:
        return self.r.delete(idx) > 0

    @timed_sync
    def read_ids(self, dp_ids: list[DatapointIdx], override_stage: int = OVERRIDE_STAGE) -> list[Datapoint]:
        dps = []
        for idx in dp_ids:
            latest_dp = self.read_latest(idx.serialize_to_string(), override_stage)
            override_dp = self.read(idx.serialize_to_string(), override_stage)
            if latest_dp.stage < override_stage:
                dp = latest_dp
            elif override_dp is not None:
                dp = override_dp
            else:
                dp = latest_dp
            dps.append(dp)
        return dps
