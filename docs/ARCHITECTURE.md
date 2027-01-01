# DispatchLab Architecture

## Components

- **FastAPI API**: authentication, ingestion, endpoint administration, replay/retry and metrics.
- **PostgreSQL**: durable events, deliveries, attempts, leases, idempotency and audit history.
- **Worker pool**: threads that claim rows, sign payloads, perform HTTPX requests and record outcomes.
- **Recovery loop**: expires leases and restores abandoned deliveries.
- **Streamlit dashboard**: operational view backed only by the FastAPI API.
- **Failure simulator**: FastAPI receiver with deterministic scenarios.

## Logical diagram

```text
Publisher -> FastAPI ingestion -> PostgreSQL transaction
                                      |
                                      +-> event
                                      +-> idempotency record
                                      +-> one delivery per matching endpoint

Workers -> claim delivery with SKIP LOCKED -> lease + attempt
        -> HTTPX POST destination
        -> lease-token guarded result update
        -> success / retry schedule / dead letter

Streamlit -> authenticated API -> PostgreSQL-backed metrics
Simulator -> in-process HTTP receiver -> deterministic status/delay
```

## State machine

```text
PENDING ---- claim ----> PROCESSING
                            |
                            +-> success -> SUCCEEDED
                            +-> retryable, attempts remain -> RETRY_SCHEDULED
                            +-> exhausted -> DEAD_LETTER
                            +-> endpoint paused -> PAUSED
                            +-> expired lease -> RETRY_SCHEDULED or DEAD_LETTER
```

Valid manual operations:

- `PAUSED -> PENDING` on endpoint resume.
- `DEAD_LETTER -> PENDING` for manual retry.
- Replay creates a new delivery; it does not mutate the original delivery.

## Transaction boundaries

Event creation, idempotency record and initial fan-out rows commit together. Worker claim and attempt creation commit together. Network I/O is outside transactions. Worker completion updates only while holding the matching lease token.

## Delivery semantics

DispatchLab provides at-least-once delivery. Stable `event.id` is emitted as `webhook-id` on every attempt. A receiver must deduplicate the webhook ID if side effects must not run twice.
