#!/usr/bin/env python3
"""M4 性能冒烟：对关键只读端点采样延迟（待定项 §9）。

用法（需后端已启动）：
  cd backend
  .\\.venv\\Scripts\\python scripts\\smoke_perf.py
  .\\.venv\\Scripts\\python scripts\\smoke_perf.py --base-url http://127.0.0.1:8000 --slug demo-lian
"""

from __future__ import annotations

import argparse
import asyncio
import statistics
import time

import httpx

DEFAULT_ROUNDS = 10


def percentile(values: list[float], pct: float) -> float:
    if not values:
        return 0.0
    ordered = sorted(values)
    index = max(0, min(len(ordered) - 1, int(round((pct / 100) * (len(ordered) - 1)))))
    return ordered[index]


async def sample(client: httpx.AsyncClient, path: str, rounds: int) -> list[float]:
    timings: list[float] = []
    for _ in range(rounds):
        start = time.perf_counter()
        response = await client.get(path)
        elapsed_ms = (time.perf_counter() - start) * 1000
        response.raise_for_status()
        timings.append(elapsed_ms)
    return timings


async def main() -> int:
    parser = argparse.ArgumentParser(description="Flower Origin API perf smoke")
    parser.add_argument("--base-url", default="http://127.0.0.1:8000")
    parser.add_argument("--rounds", type=int, default=10)
    parser.add_argument("--slug", default="demo-lian")
    args = parser.parse_args()

    base = args.base_url.rstrip("/")
    targets = [
        ("GET /health/ready", "/health/ready"),
        (f"GET /articles/{args.slug}", f"/api/v1/articles/{args.slug}"),
        ("GET /articles list", "/api/v1/articles?page=1&page_size=20"),
        ("GET /search", "/api/v1/search?q=%E8%8E%B2&page=1&page_size=20"),
    ]

    print(f"base={base} rounds={args.rounds}")
    failed = False

    async with httpx.AsyncClient(base_url=base, timeout=20.0) as client:
        for label, path in targets:
            try:
                timings = await sample(client, path, args.rounds)
            except httpx.HTTPError as exc:
                print(f"[FAIL] {label}: {exc}")
                failed = True
                continue

            p50 = percentile(timings, 50)
            p95 = percentile(timings, 95)
            print(f"[OK] {label}: p50={p50:.1f}ms p95={p95:.1f}ms avg={statistics.mean(timings):.1f}ms")

    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
