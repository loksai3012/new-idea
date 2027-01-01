# DispatchLab Implementation Plan

## Delivery phases

1. **Foundation**: FastAPI, SQLAlchemy, Alembic, configuration, authentication, logging and Docker.
2. **Persistence**: workspace, endpoint, subscription, event, delivery, attempt, idempotency and audit models.
3. **Ingestion**: validation, atomic idempotency, payload digests and transactional fan-out.
4. **Queue**: PostgreSQL `FOR UPDATE SKIP LOCKED` claims, leases, recovery and stale-worker protection.
5. **Delivery**: HTTPX requests, HMAC signing, URL security, retries and circuit breakers.
6. **Operations**: replay, retry, metrics, dashboard, simulator and SDK examples.
7. **Verification**: unit, API, PostgreSQL concurrency, security, UI, Docker and performance checks.

## Event lifecycle

`ACCEPTED -> PENDING deliveries -> PROCESSING -> SUCCEEDED | RETRY_SCHEDULED | DEAD_LETTER | PAUSED`

Event ingestion is durable before a success response is returned. Matching endpoints are selected while the event insert is held in the same transaction. Idempotent submissions reuse the original event and existing deliveries.

## Delivery lifecycle

Pending deliveries may be claimed when their destination is active and they are not protected by an unexpired lease. Claiming is atomic and creates an attempt. The HTTP exchange occurs after the transaction commits. A matching lease token is required for completion. Retryable outcomes schedule a later attempt; permanent outcomes complete immediately; exhausted deliveries become dead letters.

## Database plan

PostgreSQL is the source of truth. UUID primary keys avoid exposed sequence information. Delivery rows provide queue state and lease ownership. Attempts are append-only. Idempotency is enforced by a unique `(workspace_id, idempotency_key)` record. Foreign keys and indexes protect referential integrity and queue latency.

## Queue claim algorithm

Use a transaction with `SELECT ... FOR UPDATE SKIP LOCKED`, active endpoint filtering and endpoint concurrency reservation. The selected delivery is changed to `PROCESSING`, assigned a random lease token and lease owner, and an attempt is inserted. The transaction commits before network I/O.

## Crash recovery

Expired leases are identified independently of the normal worker loop. The incomplete attempt is marked `worker_lost`; an eligible delivery is rescheduled or dead-lettered using its existing attempt count. Lease completion requires a matching token.

## Retry policy

Full-jitter exponential backoff uses `cap = min(max_delay, initial_delay * 2 ** (attempt_number - 1))` and an injected random source. HTTP 429 and relevant 408/5xx responses retry; 2xx succeeds; connection and timeout failures retry; redirect and other 4xx responses fail permanently.

## Concurrency and fairness

Workers are threads under worker processes. Each thread uses an independent SQLAlchemy session. Each endpoint is locked during claim selection and configured concurrent capacity is checked in SQL. This avoids global queue starvation by selecting one delivery per claim loop and supports worker limits per endpoint.

## Security

The API uses a workspace bearer key. Secrets are encrypted with Fernet. Destination URLs require HTTPS except for an explicit development allowlist. DNS answers are checked for loopback, private, link-local, reserved and multicast addresses. Redirects are disabled, response bodies are truncated and network proxies are disabled.

## Testing

Core correctness uses pytest; PostgreSQL integration and concurrency tests use Docker/PostgreSQL. HTTP delivery uses injected HTTPX transports. Streamlit AppTest covers dashboard startup and controls. Ruff and mypy are used by CI. Coverage is reported and enforced for core modules where practical.

## Validation checklist

- [x] Event and fan-out persistence share one transaction
- [x] Endpoint fan-out is independent
- [x] `FOR UPDATE SKIP LOCKED` prevents duplicate active claims
- [x] Lease expiry is recovered independently
- [x] Lease tokens prevent stale completion
- [x] Retry randomness and clocks are injectable
- [x] Idempotency uniqueness and payload digest are defined
- [x] Retry and replay semantics are distinct
- [x] Raw body is retained for exact signing
- [x] SSRF validation covers URL and resolved addresses
- [x] API authentication is workspace-level
- [x] Metrics come from database records
- [x] Simulator behavior is in-process and deterministic
- [x] Docker Compose is the deployment path
- [x] Tests avoid external services
- [x] Design is one workspace and several services, not microservices
