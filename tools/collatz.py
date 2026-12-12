#!/usr/bin/env python3
"""Collatz max-steps search with block hashes (muse@home canonical form).

Usage:
    python3 collatz.py START END [--block-size 50000]
    python3 collatz.py --self-test
"""
import argparse
import hashlib
import json
import sys
import time

_cache = {1: 0}


def steps(n: int) -> int:
    path = []
    while n not in _cache:
        path.append(n)
        n = n // 2 if n % 2 == 0 else 3 * n + 1
    s = _cache[n]
    for value in reversed(path):
        s += 1
        _cache[value] = s
    return _cache[path[0]] if path else s


def block_hash(start: int, end: int) -> str:
    text = "\n".join(f"{n}:{steps(n)}" for n in range(start, end + 1))
    return hashlib.sha256(text.encode()).hexdigest()


def scan(start: int, end: int, block_size: int = 50000) -> dict:
    max_n, max_steps = start, -1
    blocks = []
    block_start = start
    while block_start <= end:
        block_end = min(block_start + block_size - 1, end)
        for n in range(block_start, block_end + 1):
            s = steps(n)
            if s > max_steps:  # ties keep the smaller n
                max_n, max_steps = n, s
        blocks.append(
            {"start": block_start, "end": block_end, "sha256": block_hash(block_start, block_end)}
        )
        block_start = block_end + 1
    return {"start": start, "end": end, "max_n": max_n, "max_steps": max_steps, "blocks": blocks}


def self_test() -> int:
    assert steps(1) == 0
    assert steps(3) == 7  # 3->10->5->16->8->4->2->1
    result = scan(1, 100000)
    assert (result["max_n"], result["max_steps"]) == (77031, 350), result
    # Known block hash from the 2,500,001-2,550,000 block agreed with Plana.
    assert (
        block_hash(2500001, 2550000)
        == "bf209e7dcf676d4df9baf72df7ea64956a7901d8b255ed0a874fb8bb1c9f38d8"
    )
    print("self-test OK: 1-100000 max is 77031 (350 steps); known block hash matches")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("start", nargs="?", type=int)
    parser.add_argument("end", nargs="?", type=int)
    parser.add_argument("--block-size", type=int, default=50000)
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        return self_test()
    if args.start is None or args.end is None or args.start < 1 or args.end < args.start:
        parser.error("give START and END with 1 <= START <= END")
    t0 = time.perf_counter()
    result = scan(args.start, args.end, args.block_size)
    result["seconds"] = round(time.perf_counter() - t0, 3)
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
