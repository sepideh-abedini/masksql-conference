import redis
from pydantic import BaseModel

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
    stage: int = -1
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

    def read_latest(self, idx: str) -> Datapoint | None:
        keys = self.r.keys(f"{idx}:*")
        last_key = sorted(keys, key=lambda k: int(k.split(":")[-1]))[-1]
        payload = self.r.get(last_key)
        if payload is None:
            return None
        dp = Datapoint.model_validate_json(payload)
        return dp

    def read_latest_override(self, idx: str) -> Datapoint | None:
        override_data = self.r.get(f"{idx}:{OVERRIDE_STAGE - 1}")
        if override_data is not None:
            override_data = Datapoint.model_validate_json(override_data)
        latest_data = self.read_latest(idx)
        if override_data is not None and latest_data.stage >= OVERRIDE_STAGE - 1:
            return override_data
        return latest_data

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

    def read_ids(self, dp_ids: list[DatapointIdx]) -> list[Datapoint]:
        dps = []
        for idx in dp_ids:
            latest_dp = self.read_latest(idx.serialize_to_string())
            dps.append(latest_dp)
        return dps

    def read_ids_override(self, dp_ids: list[DatapointIdx]) -> list[Datapoint]:
        dps = []
        for idx in dp_ids:
            latest_dp = self.read_latest_override(idx.serialize_to_string())
            dps.append(latest_dp)
        return dps
