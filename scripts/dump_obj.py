#!/usr/bin/env python3

import argparse
import json
from pathlib import Path

import redis


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("prefix", help="Redis key prefix (e.g. dp)")
    parser.add_argument("--host", default="localhost")
    parser.add_argument("--port", type=int, default=6379)
    parser.add_argument("--db", type=int, default=1)
    args = parser.parse_args()

    r = redis.Redis(
        host=args.host,
        port=args.port,
        db=args.db,
        decode_responses=True,
    )

    key = next(r.scan_iter(match=f"{args.prefix}:*"), None)
    if key is None:
        print(f"No keys found matching '{args.prefix}:*'")
        return

    payload = r.hget(key, "payload")
    if payload is None:
        print(f"Key '{key}' has no payload field")
        return

    obj = json.loads(payload)

    out = Path("obj_dump.json")
    out.write_text(json.dumps(obj, indent=2, ensure_ascii=False))

    print(f"Saved '{key}' to {out.resolve()}")


if __name__ == "__main__":
    main()
