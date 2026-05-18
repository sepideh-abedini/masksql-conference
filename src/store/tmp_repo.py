import json

import redis


class TempRepo:
    def __init__(self, host="localhost", port=6379):
        self.r = redis.Redis(host=host, port=port, db=10, decode_responses=True)
        self.r.config_set("appendonly", "yes")

    def create(self, idx: str, obj: dict):
        self.r.set(idx, json.dumps(obj))

    def read(self, idx: str) -> dict | None:
        payload = self.r.get(idx)
        if payload is None:
            return None
        return json.loads(payload)

    def read_all(self) -> list[dict]:
        keys = self.r.keys("*")
        objs = []
        for key in keys:
            objs.append(json.loads(self.r.get(key)))
        return objs
