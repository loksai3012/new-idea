# Validation Record

## Environment

- OS: Linux
- Python: 3.12
- PostgreSQL: 16 through Docker Compose
- Docker daemon: available
- Docker Compose: v2.40.3

## Round 1 – Core engine and database

Core status:

- Alembic migration applied successfully against PostgreSQL 16.
- API health and authentication passed TestClient checks.
- Endpoint creation, fan-out and idempotency passed.
- Duplicate keys reuse the original event and deliveries.
- Reused keys with different payloads return 409.
- Real PostgreSQL concurrent worker claims pass with separate sessions.
- Core signing, retry and SSRF unit checks pass.
- Failure simulator fail-first-N behavior passed.
- Streamlit AppTest startup passed.

Database state is cleaned before automated test cases so stale integration data cannot affect results.

## Round 2 – Product and recovery

The compose stack includes API, worker, PostgreSQL, simulator and dashboard. Recovery behavior is implemented through the worker lease and maintenance loop. Full service startup and browser interaction require Docker build and service startup verification.

## Clean-environment procedure

1. Create `.venv` and install `requirements-dev.txt`.
2. Start PostgreSQL.
3. Apply `alembic upgrade head`.
4. Run Ruff.
5. Run pytest.
6. Build Docker images.
7. Start Compose.
8. Check health and dashboard endpoints.
9. Exercise simulator controls and event fan-out.
10. Stop and restart services to confirm PostgreSQL persistence.

## Live Docker result

- API readiness: passed
- Simulator status: passed
- Dashboard HTTP startup: passed
- Failure-first-N demonstration: attempt 1 returned 500, attempt 2 returned 500, attempt 3 returned 200
- Stable `webhook-id` remained unchanged across all three attempts
- Duplicate idempotency key returned the original event and existing delivery
- Conflicting idempotency key returned HTTP 409
- API and worker restart preserved event history in PostgreSQL

## Actual local benchmark

Docker-backed API, 100 events, 10 concurrent publisher threads:

- Elapsed: 1.658 seconds
- Throughput: 60.31 events/second
- p50 API latency: 162.35 ms
- p95 API latency: 244.93 ms
