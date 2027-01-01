# DispatchLab

**DispatchLab – Webhook Delivery Reliability and Event Operations Platform**

Reliable events. Observable deliveries. Controlled recovery.

DispatchLab is a self-hosted, Python webhook platform that durably stores events, fans them out to subscribed endpoints, delivers them through PostgreSQL-backed workers, retries failures and exposes delivery history through FastAPI and Streamlit.

## Features

- Transactional event ingestion and fan-out
- Workspace-level API-key authentication
- Idempotent ingestion with `Idempotency-Key`
- PostgreSQL queue using `FOR UPDATE SKIP LOCKED`
- Concurrent thread workers and independent database sessions
- Worker leases, stale-worker protection and lease recovery
- Full-jitter exponential backoff and `Retry-After`
- Standard Webhooks HMAC-SHA256 signing
- Endpoint secret encryption at rest
- Dead-letter queue, manual retry and event replay
- Endpoint circuit breaker and concurrency limits
- Deterministic FastAPI failure simulator
- Streamlit operations dashboard
- Health, metrics and attempt-history APIs

## Architecture

```text
Publisher
  -> FastAPI ingestion
  -> PostgreSQL transaction (event + idempotency + deliveries)
  -> worker claim with FOR UPDATE SKIP LOCKED
  -> lease + append-only attempt
  -> signed HTTPX POST
  -> success, retry schedule or dead letter

Streamlit dashboard -> FastAPI -> PostgreSQL
Failure simulator -> deterministic HTTP responses
```

PostgreSQL is the source of truth. No Redis, broker or external queue is required. The API and worker process must share the same database.

## Reliability semantics

DispatchLab provides **at-least-once delivery**. Stable event IDs are sent as `webhook-id` on every attempt. A receiver should deduplicate `webhook-id` if repeated processing is unsafe. Exactly-once HTTP delivery is not claimed.

## Delivery states

`PENDING -> PROCESSING -> SUCCEEDED`, `RETRY_SCHEDULED`, `DEAD_LETTER`, or `PAUSED`.

- Claiming atomically marks `PROCESSING`, creates a lease and appends an attempt.
- Network I/O occurs after the claim transaction commits.
- Completion requires the matching lease token.
- Expired leases are recovered by the maintenance loop.
- Dead-lettered deliveries can be manually retried.
- Replay creates new delivery rows for an existing event and preserves event identity.

## Database

The schema contains workspaces, endpoints, endpoint subscriptions, events, deliveries, delivery attempts, idempotency records, audit logs and worker registrations. Alembic defines the migration in `alembic/versions/0001_initial.py`.

## Quick start

### Docker Compose

```bash
docker compose up --build
```

Services:

- API: http://localhost:8000
- Swagger: http://localhost:8000/docs
- Dashboard: http://localhost:8501
- Simulator: http://localhost:8001/status
- PostgreSQL: localhost:5432

Set a real local API key:

```bash
export DISPATCHLAB_API_KEY='replace-with-a-local-secret'
docker compose up --build
```

Set `DISPATCHLAB_SECRET_ENCRYPTION_KEY` to a valid Fernet key for stable secret encryption across restarts:

```bash
python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
```

### Python environment

```bash
python3.12 -m venv .venv
.venv/bin/pip install -r requirements-dev.txt
export DISPATCHLAB_DATABASE_URL='postgresql+psycopg://dispatchlab:dispatchlab@localhost:5432/dispatchlab'
export DISPATCHLAB_API_KEY='change-me-local-api-key'
alembic upgrade head
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
python -m app.workers
```

PostgreSQL must be running separately or through `docker compose up -d postgres`.

## API examples

All management and event calls use:

```text
Authorization: Bearer <DISPATCHLAB_API_KEY>
```

Create an endpoint:

```bash
curl -X POST http://localhost:8000/api/v1/endpoints \
  -H 'Authorization: Bearer change-me-local-api-key' \
  -H 'Content-Type: application/json' \
  -d '{
    "name": "Inventory Service",
    "url": "http://localhost:8001/webhooks",
    "event_types": ["order.created"],
    "max_attempts": 6,
    "initial_retry_delay": 2,
    "max_retry_delay": 300,
    "timeout_seconds": 10,
    "max_concurrent_deliveries": 3
  }'
```

Publish an event:

```bash
curl -X POST http://localhost:8000/api/v1/events \
  -H 'Authorization: Bearer change-me-local-api-key' \
  -H 'Idempotency-Key: order-ORD-1001-created' \
  -H 'Content-Type: application/json' \
  -d '{
    "event_type":"order.created",
    "data":{"order_id":"ORD-1001","amount":1499,"currency":"INR"}
  }'
```

The response contains the event ID, matched destination count and delivery IDs.

Inspect and operate deliveries:

```bash
curl -H 'Authorization: Bearer change-me-local-api-key' \
  http://localhost:8000/api/v1/deliveries

curl -X POST -H 'Authorization: Bearer change-me-local-api-key' \
  http://localhost:8000/api/v1/deliveries/<delivery-id>/retry

curl -X POST -H 'Authorization: Bearer change-me-local-api-key' \
  -H 'Content-Type: application/json' \
  -d '{"endpoint_ids":["<endpoint-id>"]}' \
  http://localhost:8000/api/v1/events/<event-id>/replay
```

Python publishing:

```python
from client.sdk import DispatchLabClient

client = DispatchLabClient(
    "http://localhost:8000",
    "change-me-local-api-key",
)
print(client.publish(
    "order.created",
    {"order_id": "ORD-1001", "amount": 1499, "currency": "INR"},
    idempotency_key="order-ORD-1001-created",
))
```

## Signing

DispatchLab emits:

- `webhook-id`: stable event ID
- `webhook-timestamp`: Unix timestamp for this attempt
- `webhook-signature`: `v1,<Base64(HMAC-SHA256(secret, webhook-id.timestamp.raw-body))>`

The secret is generated as `whsec_<base64 random bytes>`, encrypted at rest and never returned outside creation or rotation.

Use `examples/verify_signature.py` for a receiver-side constant-time verification example.

## Failure simulator

Configure the simulator:

```bash
curl -X POST http://localhost:8001/control \
  -H 'Content-Type: application/json' \
  -d '{"scenario":"fail_first_n","fail_count":2,"delay_seconds":0}'

curl http://localhost:8001/status
curl -X POST http://localhost:8001/reset
```

Scenarios include `always_success`, `fail_first_n`, `always_fail`, `rate_limit`, `timeout`, `invalid_request`, `unavailable` and configurable delay.

## Dashboard

Run with Docker Compose or:

```bash
streamlit run dashboard/app.py --server.address 0.0.0.0 --server.port 8501
```

The dashboard includes overview metrics, endpoint management, event and delivery inspection, manual retry/replay controls, failure simulation and endpoint health.

## Retry policy

The formula is:

```text
cap = min(max_delay, initial_delay * 2 ** (attempt_number - 1))
delay = random.uniform(0, cap)
```

Tests inject the random function and clock where deterministic behavior is required. HTTP 408, 429 and 500-599, timeout and connection failures retry. 2xx succeeds. Other 4xx and redirects fail permanently. A 429 `Retry-After` header is honored in seconds or HTTP-date form.

## Security

- API bearer key required on management and event endpoints
- HTTPS required for normal destinations
- Loopback, private, link-local, reserved and multicast addresses blocked by URL validation
- DNS answers revalidated before delivery
- HTTP redirects disabled
- Response excerpt limited to 1024 characters
- Proxy inheritance disabled
- Payload size bounded
- Endpoint secrets encrypted with Fernet
- No signing secret in normal API responses or logs

Application checks reduce SSRF risk but cannot eliminate all cases. Public deployments should also enforce DNS and egress restrictions at the network layer.

## Testing

```bash
.venv/bin/ruff check app dashboard simulator client examples tests
.venv/bin/python -m pytest -q
```

The suite includes unit, API, PostgreSQL concurrency, security, simulator and Streamlit AppTest coverage.

## Docker validation

```bash
docker compose up --build
docker compose ps
curl http://localhost:8000/health/ready
curl http://localhost:8001/status
docker compose down
docker compose down -v
```

The final volume-down command removes the disposable PostgreSQL test data.

## Performance

Run the load script with a local API and simulator:

```bash
PYTHONPATH=. .venv/bin/python examples/load_test.py --events 100 --concurrency 10
```

Record hardware, PostgreSQL configuration, worker count and payload size. DispatchLab does not publish invented benchmark numbers.

## Production limitations

- One application workspace, not enterprise multi-tenancy
- PostgreSQL queue is not horizontally sharded
- No global distributed rate limiter
- Streamlit uses periodic API refresh rather than WebSockets
- DNS rebinding protection requires infrastructure egress controls
- Payload retention requires an external retention policy for very large deployments

## References and licenses

- Svix: https://github.com/svix/svix-webhooks
- Hookdeck: https://hookdeck.com/docs
- Convoy: https://github.com/frain-dev/convoy
- Temporal concepts: https://docs.temporal.io/
- RQ concepts: https://python-rq.org/
- Celery concepts: https://docs.celeryq.dev/
- Standard Webhooks: https://www.standardwebhooks.com/

FastAPI, SQLAlchemy, Streamlit and HTTPX licenses remain with their respective projects. DispatchLab application code is provided in this repository.
