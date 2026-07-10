import redis
from pydantic import BaseModel

from src.store.dp_idx import InputDataIdx, DatapointIdx
from src.store.dp_repo_new import Datapoint
from src.store.state import State
from src.utils.time_utils import timed_sync


class InputData(BaseModel):
    idx: InputDataIdx
    db_id: str
    question: str
    evidence: str = ""
    gold_schema_links: dict[str, str | list[str]] = {}
    gold_value_links: dict[str, str | list[str]] = {}
    query: str


# class Datapoint(BaseModel):
#     idx: DatapointIdx
#     order: int
#     stage: int = 0
#     input: InputData
#     state: State = State()
#

class DatapointRepository:
    def __init__(self, host="localhost", port=6379):
        self.r = redis.Redis(host=host, port=port, db=1, decode_responses=True)
        self.r.config_set("appendonly", "yes")

    def create(self, obj: Datapoint) -> bool:
        return bool(
            self.r.hset(
                obj.idx.serialize_to_string(),
                mapping={
                    "stage": obj.stage,
                    "payload": obj.model_dump_json(),
                },
            )
        )

    def read(self, idx: DatapointIdx) -> Datapoint | None:
        payload = self.r.hget(idx.serialize_to_string(), "payload")
        if payload is None:
            return None
        return Datapoint.model_validate_json(payload)

    def read_stage(self, idx: str) -> int | None:
        stage = self.r.hget(idx, "stage")
        if stage is None:
            return None
        return int(stage)

    def list_expr_dps(self, eid: str) -> list[Datapoint]:
        keys = self.r.keys(f"{eid}:*")
        dps = []
        for key in keys:
            data = self.r.hget(key, "payload")
            if data is None:
                continue
            dps.append(Datapoint.model_validate_json(data))
        return dps

    def upsert(self, obj: Datapoint) -> bool:
        res = self.r.hset(
            obj.idx.serialize_to_string(),
            mapping={
                "stage": obj.stage,
                "payload": obj.model_dump_json(),
            },
        )
        return True

    def delete(self, idx: str) -> bool:
        return self.r.delete(idx) > 0

    @timed_sync
    def read_ids(self, dp_ids: list[DatapointIdx]) -> list[Datapoint]:
        dps = []
        for idx in dp_ids:
            dp = self.read(idx)
            if dp is not None:
                dps.append(dp)
        return dps
