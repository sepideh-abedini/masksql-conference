import redis
from pydantic import BaseModel
from typing import Any


class Datapoint(BaseModel):
    eid: str
    did: str
    stage: int = 0
    input: dict[str, Any]
    output: dict[str, Any]

    @property
    def idx(self):
        return f"{self.eid}:{self.did}:{self.stage}"


class RedisCRUD:
    def __init__(self, host='localhost', port=6379, db=0):
        self.r = redis.Redis(host=host, port=port, db=db)
        self.r.config_set("appendonly", "yes")

    def create(self, obj: Datapoint):
        self.r.set(obj.idx, obj.model_dump_json())

    def read(self, idx: str) -> Datapoint | None:
        val = self.r.get(idx)
        if val is None:
            return None
        return Datapoint.model_validate_json(val)

    def update(self, obj: Datapoint):
        if self.r.exists(obj.idx):
            self.r.set(obj.idx, obj.model_dump_json())
            return True
        return False

    def delete(self, idx: str):
        return self.r.delete(idx) > 0
