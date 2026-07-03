#!/usr/bin/env python3

import argparse
import json
import subprocess

import redis


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("prefix", help="Redis key prefix (e.g. dp)")
    parser.add_argument("object_id", help="Object id (without prefix)")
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

    key = f"{args.prefix}:{args.object_id}"

    payload = r.hget(key, "payload")
    if payload is None:
        print(f"Key not found: {key}")
        return

    pretty = json.dumps(json.loads(payload), indent=2, ensure_ascii=False)

    try:
        subprocess.run(["less", "-R"], input=pretty, text=True, check=True)
    except FileNotFoundError:
        print(pretty)


if __name__ == "__main__":
    main()