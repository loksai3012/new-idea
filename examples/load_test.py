import argparse
import concurrent.futures
import time

import httpx


def publish(base_url: str, api_key: str, index: int) -> tuple[int, float]:
    started = time.perf_counter()
    response = httpx.post(
        base_url.rstrip("/") + "/api/v1/events",
        headers={
            "Authorization": f"Bearer {api_key}",
            "Idempotency-Key": f"load-{index}",
        },
        json={
            "event_type": "load.test",
            "data": {"index": index, "payload": "x" * 256},
        },
        timeout=10,
    )
    response.raise_for_status()
    return index, time.perf_counter() - started


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--base-url", default="http://localhost:8000")
    parser.add_argument("--api-key", default="change-me-local-api-key")
    parser.add_argument("--events", type=int, default=100)
    parser.add_argument("--concurrency", type=int, default=10)
    args = parser.parse_args()

    started = time.perf_counter()
    latencies = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.concurrency) as pool:
        futures = [
            pool.submit(publish, args.base_url, args.api_key, index) for index in range(args.events)
        ]
        for future in concurrent.futures.as_completed(futures):
            _, latency = future.result()
            latencies.append(latency)
    elapsed = time.perf_counter() - started
    latencies.sort()
    p50 = latencies[len(latencies) // 2]
    p95 = latencies[min(len(latencies) - 1, int(len(latencies) * 0.95))]
    print(
        {
            "events": args.events,
            "concurrency": args.concurrency,
            "elapsed_seconds": round(elapsed, 3),
            "events_per_second": round(args.events / elapsed, 2),
            "p50_latency_ms": round(p50 * 1000, 2),
            "p95_latency_ms": round(p95 * 1000, 2),
        }
    )


if __name__ == "__main__":
    main()
