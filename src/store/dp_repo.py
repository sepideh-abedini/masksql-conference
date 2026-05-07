import redis

from pydantic import BaseModel
from typing import Any

type State = dict[str, Any]


class Datapoint(BaseModel):
    eid: str
    did: str
    stage: int = 0
    input: dict[str, Any]
    state: State

    @property
    def idx(self):
        return f"{self.eid}:{self.did}"


class DatapointRepository:
    def __init__(self, host="localhost", port=6379):
        self.r = redis.Redis(host=host, port=port, db=1, decode_responses=True)
        self.r.config_set("appendonly", "yes")

    def create(self, obj: Datapoint) -> bool:
        return bool(
            self.r.hset(
                obj.idx,
                mapping={
                    "stage": obj.stage,
                    "payload": obj.model_dump_json(),
                },
            )
        )

    def read(self, idx: str) -> Datapoint | None:
        payload = self.r.hget(idx, "payload")
        if payload is None:
            return None
        return Datapoint.model_validate_json(payload)

    def read_stage(self, idx: str) -> int | None:
        stage = self.r.hget(idx, "stage")
        if stage is None:
            return None
        return int(stage)

    def upsert(self, obj: Datapoint) -> bool:
        res = self.r.hset(
            obj.idx,
            mapping={
                "stage": obj.stage,
                "payload": obj.model_dump_json(),
            },
        )
        return True

    def delete(self, idx: str) -> bool:
        return self.r.delete(idx) > 0
