````
# DISPATCHLAB – WEBHOOK DELIVERY RELIABILITY & EVENT OPERATIONS PLATFORM
## MASTER PROMPT FOR COMPLETE SOFTWARE DEVELOPMENT FROM SCRATCH

You are a principal Python engineer, distributed-systems engineer, backend architect, database engineer, security engineer and quality assurance engineer.

Your assignment is to build a complete, advanced and professional software product named:

**DispatchLab – Webhook Delivery Reliability and Event Operations Platform**

You must work directly inside the currently opened GitHub repository.

You are responsible for the entire engineering lifecycle:

1. Inspect the existing repository.
2. Research existing webhook and event-delivery products.
3. Design and validate the architecture.
4. Create all required project files.
5. Implement the backend and dashboard.
6. Implement the durable delivery queue.
7. Implement concurrent workers.
8. Implement retries and failure recovery.
9. Implement event signing and idempotency.
10. Implement the failure simulator.
11. Implement monitoring and event inspection.
12. Create comprehensive automated tests.
13. Execute the application.
14. Perform at least two independent full validation rounds.
15. Fix all discovered defects.
16. Verify Docker deployment.
17. Create professional documentation.
18. Prepare an interview guide.

Do not just provide suggestions, code snippets or a project structure. Actually implement the application inside the repository.

The result must be a functioning product with genuine backend engineering, not a static dashboard.

Keep all application implementation in Python.

Prefer explicit, maintainable and testable code over unnecessarily complicated abstractions.

---

# PART 1 – PRODUCT VISION

## Product identity

Product name: DispatchLab

Full name: Webhook Delivery Reliability and Event Operations Platform.

Tagline: Reliable events. Observable deliveries. Controlled recovery.

Category: Developer tools, backend infrastructure, event-driven systems and webhook reliability.

## Problem statement

Modern applications exchange events through HTTP webhooks.

For example, an e-commerce application may send an order-created event to multiple services:

- Payment processing.
- Inventory management.
- Shipping management.
- Customer notification.

However, receiving and delivering events reliably is difficult.

Common problems include:

- Destination services being unavailable.
- Network timeouts.
- HTTP 5xx responses.
- Duplicate event submissions.
- Failed webhook deliveries.
- Lost events after server crashes.
- Lack of delivery history.
- No automated retry mechanism.
- Difficulty reproducing production failures.
- Lack of visibility into event-processing failures.

Developers often implement these systems repeatedly in different applications.

## Product solution

DispatchLab is a self-hosted webhook reliability platform.

It accepts events from applications, stores them durably, routes them to subscribed endpoints, delivers them asynchronously and manages failures through retries and replay.

It also provides an interactive dashboard for inspecting event histories and simulating failures.

## Main product workflow

1. Register one or more webhook destinations.
2. Configure event subscriptions.
3. An application submits an event to DispatchLab.
4. DispatchLab validates and persists the event.
5. It generates delivery records for matching endpoints.
6. Background workers claim pending deliveries.
7. Workers sign and send HTTP requests.
8. Delivery results are recorded.
9. Failed deliveries are retried using configured policies.
10. Exhausted deliveries enter the dead-letter queue.
11. Developers inspect attempts and manually retry or replay events.
12. Dashboard metrics provide visibility into system reliability.

## Main differentiator

**Failure Simulation and Delivery Recovery Lab**

Developers should be able to simulate unreliable downstream services and observe how DispatchLab handles them.

Examples:

- Endpoint fails for the first three attempts and then succeeds.
- Endpoint always returns HTTP 500.
- Endpoint returns HTTP 429 with Retry-After.
- Endpoint takes too long to respond.
- Endpoint becomes unavailable.
- Worker crashes after claiming a delivery.

The platform should make these situations reproducible and observable.

---

# PART 2 – EXISTING PRODUCT RESEARCH

Study the following existing products and repositories before deciding the final implementation details.

These projects are references. Do not copy their complete implementations.

## 1. Svix

Repository:

https://github.com/svix/svix-webhooks

Study:
- Event persistence.
- Delivery attempts.
- HMAC signatures.
- Idempotency.
- Delivery retries.
- Dead-letter handling.
- Event observability.
- Endpoint management.
- Secret rotation.

Documentation:

https://docs.svix.com/

## 2. Hookdeck

Documentation:

https://hookdeck.com/docs

Study:
- Event inspection.
- Delivery history.
- Retry mechanisms.
- Manual retry.
- Event replay.
- Destination monitoring.
- Delivery failure visibility.
- Event filtering.
- Rate limiting.

## 3. Convoy

Repository:

https://github.com/frain-dev/convoy

Study:
- Event fan-out.
- Endpoint management.
- Retry policies.
- Circuit breakers.
- Rate limiting.
- Delivery observability.
- Customer-facing debugging.

## 4. Temporal

Documentation:

https://docs.temporal.io/

Study:
- Durable execution.
- Worker failure recovery.
- Retry policies.
- Task lifecycle.
- Idempotency.
- Reliable background processing.

Do not use Temporal as a dependency in this project.

## 5. RQ

Documentation:

https://python-rq.org/

Study:
- Python background jobs.
- Worker execution.
- Scheduling.
- Job lifecycle.
- Failure handling.

Do not use RQ as the core queue engine. Implement the queue using PostgreSQL.

## 6. Celery

Documentation:

https://docs.celeryq.dev/

Study:
- Task execution.
- Retries.
- Scheduling.
- Worker lifecycle.
- Task acknowledgement.
- Idempotency.

Do not add Celery merely to avoid implementing the delivery engine yourself.

## Reference implementation principles

- Study product capabilities.
- Understand architecture.
- Identify useful engineering patterns.
- Compare reliability guarantees.
- Reuse ideas, not copied source implementations.
- Check relevant open-source licenses.
- Attribute external references.

Create:

`docs/REFERENCE_RESEARCH.md`

For every reference, explain:
- Main product purpose.
- Relevant features.
- Engineering concepts learned.
- Which ideas are incorporated.
- Which features are deliberately excluded.

---

# PART 3 – PLAN VALIDATION BEFORE CODING

Do not immediately generate source files.

First inspect the current repository and development environment.

## Step 1: Repository inspection

Identify:
- Existing files.
- Git branch.
- Remote configuration.
- Available Python version.
- Available Docker environment.
- Database availability.
- Existing code.
- Repository initialization state.

Do not assume the default Git branch is `main`.

Do not delete useful existing files.

If the repository is empty, initialize files directly rather than attempting to clone a nonexistent remote branch.

## Step 2: Create the architecture plan

Create:

- `docs/IMPLEMENTATION_PLAN.md`
- `docs/ARCHITECTURE.md`
- `docs/ARCHITECTURE_DECISIONS.md`
- `docs/TECHNICAL_RISKS.md`
- `docs/REFERENCE_RESEARCH.md`

Define:
- Service architecture.
- Event lifecycle.
- Delivery lifecycle.
- Database schema.
- Queue-claiming strategy.
- Worker concurrency.
- Retry algorithm.
- Lease and crash-recovery strategy.
- Idempotency rules.
- Security requirements.
- Testing approach.
- Docker services.
- Feature milestones.

## Step 3: Validate the plan

Independently verify:

1. Event ingestion and delivery persistence are atomic.
2. Fan-out works independently for different destinations.
3. Multiple workers cannot claim the same active delivery simultaneously.
4. Expired worker leases can be recovered.
5. A stale worker cannot overwrite a newer delivery result.
6. Retry delays are deterministic in tests.
7. Duplicate event submissions are handled correctly.
8. Replay and retry have distinct definitions.
9. Signature verification uses the exact raw request body.
10. Delivery URLs are protected against SSRF.
11. Database transactions are correctly scoped.
12. API authentication is present.
13. Dashboard metrics come from actual records.
14. Failure simulation can be tested without public endpoints.
15. The project can run entirely through Docker Compose.
16. Tests can run independently of external services.
17. The architecture remains appropriate for a portfolio project.

Correct the plan before implementation.

Create a validation checklist and record the results.

Proceed without asking for unnecessary confirmation.

---

# PART 4 – TECHNOLOGY STACK

Use this stack.

| Component | Technology |
|---|---|
| Language | Python 3.12 |
| Backend API | FastAPI |
| Dashboard | Streamlit |
| Database | PostgreSQL |
| ORM | SQLAlchemy 2.x |
| Migrations | Alembic |
| Request validation | Pydantic |
| HTTP client | HTTPX |
| Background workers | Custom Python workers |
| Queue coordination | PostgreSQL row-level locking |
| Concurrency | Python threads / worker processes |
| Webhook signatures | Standard Webhooks HMAC-SHA256 |
| Secret encryption | Cryptography |
| Testing | Pytest |
| API testing | HTTPX |
| Integration testing | Real PostgreSQL test database |
| UI testing | Streamlit AppTest |
| Formatting and linting | Ruff |
| Containerization | Docker Compose |
| CI | GitHub Actions |

Do not use:
- Redis as the main queue.
- Celery.
- RQ.
- RabbitMQ.
- Kafka.
- Temporal.
- Kubernetes.
- Node.js.
- React.
- JavaScript application code.
- External LLM APIs.

The core queue engine must be implemented using PostgreSQL and Python.

Use FastAPI for the API, Streamlit for the dashboard and separate Python processes for API, worker and demo receiver.

Use compatible maintained versions and pin dependencies.

---

# PART 5 – SINGLE-WORKSPACE PRODUCT MODEL

Keep Version 1 focused on one self-hosted workspace.

Do not implement complex enterprise multi-tenancy or subscription billing.

Implement:

- One application workspace.
- Workspace-level API key.
- Multiple destinations.
- Event-type subscriptions.
- Event history.
- Delivery history.
- Worker configuration.

Require an API key for event ingestion and management API calls.

Store the API key in an environment variable during the local deployment.

Do not expose the key to browser-side code.

The Streamlit server may use the configured key when calling FastAPI.

Provide a safe local development configuration.

---

# PART 6 – EVENT INGESTION API

Implement an event ingestion API.

Example:

`POST /api/v1/events`

Example request:

```json
{
  "event_type": "order.created",
  "data": {
    "order_id": "ORD-1001",
    "amount": 1499,
    "currency": "INR"
  }
}
```

Support:
- Event-type validation.
- JSON payload validation.
- Request-size limits.
- Idempotency-Key header.
- Event ID generation.
- Event timestamp.
- Event persistence.
- Matching endpoint lookup.
- Delivery fan-out.
- Scheduled delivery time, where provided.

A valid event must be stored before the API reports successful acceptance.

All matching delivery records must be created within the same database transaction as the event record.

If delivery-record creation fails, the event transaction must roll back.

Do not acknowledge an event that has not been durably persisted.

Return:
- Event ID.
- Acceptance status.
- Number of matching destinations.
- Created delivery IDs.

---

# PART 7 – ENDPOINT MANAGEMENT

Allow developers to register webhook destinations.

Example:

```json
{
  "name": "Inventory Service",
  "url": "https://example.com/webhooks/inventory",
  "event_types": [
    "order.created",
    "order.cancelled"
  ],
  "max_attempts": 6,
  "initial_retry_delay": 2,
  "max_retry_delay": 300,
  "timeout_seconds": 10,
  "max_concurrent_deliveries": 3
}
```

Implement:

- Create endpoint.
- List endpoints.
- View endpoint details.
- Update endpoint.
- Pause endpoint.
- Resume endpoint.
- Delete or archive endpoint.
- Generate signing secret.
- Rotate endpoint secret.
- Configure event subscriptions.
- Configure retry policies.
- Configure timeout.
- Configure delivery concurrency.

Endpoint secret must be displayed once at creation or rotation.

Store the secret encrypted at rest.

Use a configured encryption key supplied through environment variables.

Never store plaintext secrets in logs or normal API responses.

---

# PART 8 – EVENT FAN-OUT

A single event may match multiple webhook endpoints.

Example:

`order.created`

May match:
- Payment service.
- Inventory service.
- Shipping service.

For every matching endpoint, create a separate delivery record.

Each delivery must have its own:
- Delivery ID.
- Destination endpoint.
- Status.
- Attempt count.
- Scheduling information.
- Error information.
- Delivery history.

A failure at one endpoint must not stop delivery to other endpoints.

Implement fan-out within the same transaction as event persistence.

Prevent duplicate deliveries for the same event and endpoint unless an explicit replay operation is requested.

---

# PART 9 – DURABLE POSTGRESQL DELIVERY QUEUE

This is the main engineering component.

Do not use Redis or an external task-queue framework.

Use PostgreSQL as the durable source of truth.

Implement a delivery state machine.

States:

- PENDING
- PROCESSING
- RETRY_SCHEDULED
- SUCCEEDED
- DEAD_LETTER
- PAUSED

Document all valid state transitions.

## Atomic worker claiming

Use PostgreSQL transactions with:

`SELECT ... FOR UPDATE SKIP LOCKED`

Claim deliveries that are:
- Pending, or retry scheduled.
- Due for execution.
- Associated with active destinations.
- Not currently protected by an unexpired lease.

Within a short transaction:

1. Select an eligible delivery.
2. Lock the row.
3. Mark it PROCESSING.
4. Generate a unique lease token.
5. Set a lease expiration time.
6. Record worker ownership.
7. Create a delivery-attempt record.
8. Commit the transaction.

Perform the external HTTP request after the claim transaction commits.

Never keep a database transaction open while waiting for an external HTTP endpoint.

Use multiple workers or worker threads so concurrent processing is supported.

Each worker must use its own database session.

Do not share SQLAlchemy sessions between worker threads.

## Lease recovery

Every claimed delivery must have:
- Worker ID.
- Lease token.
- Lease expiration time.

Implement lease renewal where needed.

If a worker crashes:

1. The lease expires.
2. A recovery process identifies expired PROCESSING records.
3. The unfinished attempt is marked as abandoned or worker_lost.
4. The delivery is rescheduled or sent to dead-letter handling based on its attempt policy.

When a worker records completion, update the delivery only if its lease token still matches.

This prevents an old worker from overwriting a newer worker's result.

Implement concurrency tests proving that two workers do not claim the same active delivery simultaneously.

## Delivery semantics

Document the guarantee accurately:

**At-least-once delivery.**

A webhook may be sent more than once if a worker crashes after the receiver accepts the event but before the sender records success.

Do not claim exactly-once delivery.

Use stable event IDs to help receiving applications deduplicate repeated deliveries.

---

# PART 10 – DELIVERY WORKERS

Implement custom Python background workers.

Worker responsibilities:

1. Claim due deliveries.
2. Load the associated event.
3. Load the destination.
4. Create signed request headers.
5. Send an HTTP POST using HTTPX.
6. Apply configured timeouts.
7. Capture status code.
8. Capture response latency.
9. Capture a safe response-body excerpt.
10. Determine retry or success.
11. Persist the attempt.
12. Schedule another attempt or complete the delivery.

Support configurable:
- Number of worker threads.
- HTTP timeout.
- Polling interval.
- Lease duration.
- Maximum attempt count.
- Shutdown grace period.

Implement graceful worker shutdown.

Worker crashes must not permanently lose claimed work.

---

# PART 11 – RETRY ENGINE

Implement configurable retries.

Use exponential backoff with full jitter.

Suggested formula:

`cap = min(max_delay, initial_delay * 2 ** (attempt_number - 1))`

`delay = random.uniform(0, cap)`

Use injected clock and random functions in tests so retry calculations are deterministic.

Support Retry-After for HTTP 429 and relevant temporary responses where valid.

Define a clear retry classification.

Example:

| Result | Treatment |
|---|---|
| 2xx | Success |
| Connection failure | Retry |
| Timeout | Retry |
| HTTP 408 | Retry |
| HTTP 429 | Retry |
| HTTP 500–599 | Retry |
| Other 4xx | Permanent failure by default |
| 3xx | Treat as failure; do not follow redirects |

Retry exhausted deliveries must enter DEAD_LETTER.

Every attempt must remain recorded.

Do not overwrite old attempt history.

Expose retry policy information through the API and dashboard.

---

# PART 12 – DEAD-LETTER QUEUE AND EVENT RECOVERY

Implement dead-letter functionality.

When a delivery exhausts its configured retry attempts:

- Mark it DEAD_LETTER.
- Preserve its original event.
- Preserve its delivery history.
- Preserve the last failure reason.
- Make it visible in the dashboard.

Allow manual retry of a dead-letter delivery.

Distinguish:

### Retry

Attempts the same delivery again using its existing event and delivery identity.

### Replay

Creates a new delivery record for an existing event and selected destination or destinations.

Maintain the relationship between an original delivery and replayed deliveries.

Preserve stable event identity where required for receiver deduplication.

Store replay metadata and audit history.

---

# PART 13 – IDEMPOTENCY

Implement idempotent event ingestion.

Accept an `Idempotency-Key` header.

Use a unique constraint scoped to the workspace.

Rules:

- Same key + same request payload: return the original event and its existing deliveries.
- Same key + different payload: return HTTP 409 Conflict.
- Different key: create a new event.

Calculate a stable payload digest.

Handle concurrent submissions safely using database uniqueness and transaction handling.

Create tests for duplicate submissions and concurrent requests.

Do not claim that the receiving application is protected against duplicate side effects automatically.

Document that receivers should also use the stable webhook event ID for their own deduplication.

---

# PART 14 – WEBHOOK SIGNATURES

Use the open Standard Webhooks signing convention.

Reference:

https://github.com/standard-webhooks/standard-webhooks/blob/main/spec/standard-webhooks.md

Use HMAC-SHA256 for Version 1.

Generate cryptographically random endpoint secrets.

Use a `whsec_` prefix and Base64 serialization as specified by Standard Webhooks.

For every delivery attempt, calculate a fresh timestamp and signature over:

`event_id.timestamp.raw_body`

Send headers:

- `webhook-id`
- `webhook-timestamp`
- `webhook-signature`

Reuse the event ID across retries of the same event.

Recalculate the signature timestamp and signature for each attempt.

Implement:
- Secret generation.
- Secret encryption.
- Secret rotation.
- Signature generation.
- Constant-time signature verification.
- A small Python verification helper for webhook receivers.

Never expose endpoint secrets in:
- Logs.
- Normal database query output.
- Dashboard event history.
- Error responses.

Store the original serialized payload bytes so signing and delivery use exactly the same body.

Do not parse and reserialize JSON differently between signature generation and HTTP transmission.

---

# PART 15 – SECURITY AND SSRF PROTECTION

Webhook delivery involves requests to user-configured URLs.

This is a critical security risk.

Implement URL validation and SSRF prevention.

Requirements:

- Require HTTPS for normal external destinations.
- Permit localhost/internal test destinations only through explicit development configuration.
- Block loopback destinations.
- Block private IP ranges.
- Block link-local IPs.
- Block cloud metadata addresses.
- Block reserved and multicast addresses.
- Resolve DNS and verify all returned addresses.
- Validate destinations before delivery.
- Revalidate destinations during each attempt.
- Disable automatic redirects.
- Limit response size.
- Apply short configurable connection and read timeouts.
- Disable unintended proxy inheritance when sending to validated destinations.
- Never allow arbitrary host overrides.

Provide a dedicated development allowlist for the built-in simulator service.

Document DNS-rebinding limitations and recommend network-level egress restrictions for public production deployment.

Do not claim that application-level DNS checks alone eliminate every SSRF scenario.

Additional protections:
- Request body size limit.
- JSON validation.
- API key protection.
- Parameterized SQL.
- Encryption of endpoint secrets.
- Safe logging.
- Redaction of authorization and sensitive headers.
- Retention limits for stored event payloads.
- Security tests.

Do not implement unrestricted multi-tenant public hosting.

Version 1 should be a single-workspace, self-hosted developer tool.

---

# PART 16 – FAILURE SIMULATOR

This is the signature product feature.

Create a small Python webhook receiver simulator.

It should support configurable scenarios.

### Scenario A: Always successful

Returns HTTP 200 for every request.

### Scenario B: Fail first N attempts

Returns HTTP 500 for the first configurable number of attempts and then returns HTTP 200.

### Scenario C: Always failing

Always returns HTTP 500.

### Scenario D: Rate limited

Returns HTTP 429 and a valid Retry-After header.

### Scenario E: Slow endpoint

Delays response beyond the sender's configured timeout.

### Scenario F: Unavailable endpoint

Simulates connection failure or temporary unavailability.

### Scenario G: Invalid request

Returns a controlled 4xx response.

### Scenario controls

Allow users to:
- Select a scenario.
- Configure failure count.
- Configure response delay.
- Reset the scenario counter.
- View received request count.
- View request history.

Keep all simulated scenarios deterministic.

Provide a sample scenario:

"Fail twice, then succeed."

Expected demonstration:

Attempt 1 → HTTP 500

Attempt 2 → HTTP 500

Attempt 3 → HTTP 200

The dashboard should display the attempt timeline and final successful status.

Do not use external endpoints for automated failure-simulation tests.

---

# PART 17 – CIRCUIT BREAKER

Implement an endpoint-level circuit breaker as an advanced reliability feature.

States:

- CLOSED
- OPEN
- HALF_OPEN

Rules:

1. Start in CLOSED.
2. Track consecutive retryable failures per endpoint.
3. Open the circuit when the configured threshold is reached.
4. Delay further deliveries during the open period.
5. After cooldown, permit a single controlled probe.
6. If the probe succeeds, close the circuit.
7. If the probe fails, reopen the circuit and apply another cooldown.

Use database transactions and endpoint-level locking to prevent multiple simultaneous half-open probes.

Do not allow one failing endpoint to block other endpoints.

Show circuit state in the dashboard.

Create deterministic tests for all transitions.

---

# PART 18 – RATE LIMITING AND CONCURRENCY CONTROL

Implement simple endpoint-level delivery limits.

Support:
- Maximum concurrent in-flight deliveries per endpoint.
- Optional configurable deliveries-per-second limit.
- Worker concurrency configuration.

Enforce concurrency in the database claim transaction, not only with an in-memory counter.

Use endpoint-level locking when reserving available capacity.

If an endpoint has reached its limit, keep its deliveries eligible for later processing without repeatedly claiming and releasing them.

Avoid unfair scheduling caused by a continuously busy endpoint.

Document the scheduling rules.

Test two or more endpoints with different configured limits.

Do not implement a complex distributed token-bucket infrastructure in Version 1.

---

# PART 19 – DELIVERY OBSERVABILITY

Record each delivery attempt.

Attempt information should include:

- Attempt ID.
- Delivery ID.
- Attempt number.
- Started time.
- Completed time.
- Duration.
- Destination.
- HTTP status code.
- Failure reason.
- Response excerpt.
- Retry decision.
- Next retry time.
- Worker ID.

Do not store complete sensitive request credentials.

The dashboard should allow developers to inspect:
- Event timeline.
- All associated deliveries.
- Individual attempts.
- Request metadata.
- Response metadata.
- Retry history.
- Dead-letter status.
- Circuit-breaker state.

Implement structured logging with correlation IDs.

Add:
- Health endpoints.
- Queue depth.
- Pending deliveries.
- Processing deliveries.
- Retry backlog.
- Dead-letter count.
- Delivery success rate.
- Failure rate.
- Average latency.
- p95 latency where the sample count is sufficient.

Use actual database records for all metrics.

Do not display hardcoded statistics.

Optionally expose a Prometheus-compatible metrics endpoint using a small maintained Python library.

---

# PART 20 – API DESIGN

Use FastAPI.

All endpoints must have request validation, response models and useful error handling.

Implement:

### Health

GET `/health/live`

GET `/health/ready`

### Endpoint management

POST `/api/v1/endpoints`

GET `/api/v1/endpoints`

GET `/api/v1/endpoints/{endpoint_id}`

PATCH `/api/v1/endpoints/{endpoint_id}`

DELETE `/api/v1/endpoints/{endpoint_id}`

POST `/api/v1/endpoints/{endpoint_id}/pause`

POST `/api/v1/endpoints/{endpoint_id}/resume`

POST `/api/v1/endpoints/{endpoint_id}/rotate-secret`

### Event ingestion and retrieval

POST `/api/v1/events`

GET `/api/v1/events`

GET `/api/v1/events/{event_id}`

### Delivery management

GET `/api/v1/deliveries`

GET `/api/v1/deliveries/{delivery_id}`

GET `/api/v1/deliveries/{delivery_id}/attempts`

POST `/api/v1/deliveries/{delivery_id}/retry`

POST `/api/v1/events/{event_id}/replay`

### Analytics

GET `/api/v1/metrics/overview`

GET `/api/v1/metrics/endpoints`

GET `/api/v1/metrics/deliveries`

### System

GET `/health/live`

GET `/health/ready`

Use pagination and filters where appropriate.

Filter delivery history by:
- Status.
- Endpoint.
- Event type.
- Date range.
- Attempt count.

Document API behavior and example requests in OpenAPI and README.

Do not introduce unnecessary endpoints.

---

# PART 21 – STREAMLIT DASHBOARD

Create a professional developer-oriented dashboard using Python and Streamlit.

Use a modern dark theme.

The UI must be clean, usable and responsive.

Create the following areas.

## 1. Overview

Show:
- Events received.
- Successful deliveries.
- Failed deliveries.
- Pending deliveries.
- Retrying deliveries.
- Dead-letter deliveries.
- Active endpoints.
- Queue depth.
- Recent activity.

## 2. Endpoints

Show:
- Endpoint name.
- Destination URL with safe masking where needed.
- Subscribed event types.
- Active or paused status.
- Circuit-breaker state.
- Delivery success rate.
- Retry configuration.

Provide endpoint creation and editing forms.

## 3. Event explorer

Show:
- Event ID.
- Event type.
- Received time.
- Number of matching endpoints.
- Overall delivery status.
- Payload preview.
- Associated deliveries.

Allow search and filtering.

## 4. Delivery inspector

Show:
- Delivery status.
- Destination.
- Attempt count.
- Request information.
- Response status.
- Failure reason.
- Retry history.
- Next scheduled retry.

## 5. Retry and replay

Provide manual:
- Retry delivery.
- Replay event.
- Bulk retry for eligible selected deliveries.

Add confirmation and audit history.

## 6. Failure simulation laboratory

Allow users to select:
- Always success.
- Fail first N attempts.
- Always fail.
- Rate limit.
- Timeout.
- Unavailable endpoint.

Display the resulting delivery attempts live or through polling.

## 7. Reliability analytics

Display:
- Success rate.
- Retry rate.
- Dead-letter rate.
- Response latency.
- Endpoint health.
- Queue depth trends.
- Top failing destinations.

## 8. System monitor

Show:
- Worker status.
- Active worker count.
- Database health.
- Pending queue.
- Lease recovery statistics.
- Recent worker errors.

Use actual backend data.

Do not implement expensive real-time WebSocket infrastructure. Simple periodic refresh is sufficient for Version 1.

---

# PART 22 – DATABASE DESIGN

Use PostgreSQL as the source of truth.

Use SQLAlchemy 2.x and Alembic.

Create normalized tables.

### workspaces

- id
- name
- created_at

### endpoints

- id
- workspace_id
- name
- url
- encrypted_secret
- status
- circuit_state
- circuit_open_until
- failure_streak
- max_attempts
- initial_retry_delay
- max_retry_delay
- timeout_seconds
- max_concurrent_deliveries
- rate_limit_per_second
- created_at
- updated_at

### endpoint_subscriptions

- id
- endpoint_id
- event_type
- created_at

### events

- id
- workspace_id
- event_type
- payload_json
- payload_raw
- payload_digest
- idempotency_key
- created_at
- scheduled_at

### deliveries

- id
- event_id
- endpoint_id
- status
- attempt_count
- available_at
- lease_token
- lease_owner
- lease_expires_at
- last_error
- completed_at
- replay_of_delivery_id
- created_at
- updated_at

### delivery_attempts

- id
- delivery_id
- attempt_number
- worker_id
- started_at
- completed_at
- latency_ms
- http_status_code
- outcome
- error_type
- error_message
- response_excerpt
- next_retry_at

### idempotency_records

- id
- workspace_id
- idempotency_key
- payload_digest
- event_id
- created_at

### audit_logs

- id
- workspace_id
- action
- resource_type
- resource_id
- metadata_json
- created_at

### worker_registry

- id
- worker_id
- status
- last_heartbeat
- started_at

Add appropriate:
- Unique constraints.
- Foreign keys.
- Indexes.
- Transactions.
- Database-level consistency checks.

Use parameterized queries.

Persist all important state transitions.

Do not hold transactions open during external HTTP requests.

---

# PART 23 – WORKER CONCURRENCY AND FAILURE RECOVERY

Implement a correct PostgreSQL-backed claim mechanism.

Use `FOR UPDATE SKIP LOCKED`.

Ensure:
- Multiple workers claim distinct deliveries.
- Claims are atomic.
- Leases are recorded.
- HTTP requests occur outside database locks.
- Lease ownership is verified on result updates.
- Expired leases can be recovered.
- Worker heartbeat is maintained.
- Graceful shutdown is supported.
- Failed workers do not permanently retain deliveries.

Create a separate delivery recovery service or worker maintenance loop.

Implement the recovery flow:
1. Detect expired leases.
2. Identify incomplete attempts.
3. Mark attempts as worker_lost where appropriate.
4. Reschedule eligible deliveries.
5. Move exhausted deliveries to DEAD_LETTER.
6. Record recovery events.

Test actual concurrent worker claims against PostgreSQL.

Do not claim PostgreSQL concurrency correctness based only on SQLite tests.

---

# PART 24 – PROJECT DIRECTORY STRUCTURE

Create:

```text
dispatchlab/
│
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── api/
│   │   ├── dependencies.py
│   │   ├── endpoints.py
│   │   ├── events.py
│   │   ├── deliveries.py
│   │   ├── metrics.py
│   │   └── health.py
│   │
│   ├── core/
│   │   ├── config.py
│   │   ├── security.py
│   │   ├── logging.py
│   │   └── errors.py
│   │
│   ├── models/
│   │   ├── endpoint.py
│   │   ├── event.py
│   │   ├── delivery.py
│   │   ├── attempt.py
│   │   └── worker.py
│   │
│   ├── schemas/
│   │   ├── endpoint.py
│   │   ├── event.py
│   │   ├── delivery.py
│   │   └── metrics.py
│   │
│   ├── services/
│   │   ├── endpoint_service.py
│   │   ├── event_service.py
│   │   ├── fanout_service.py
│   │   ├── delivery_service.py
│   │   ├── retry_service.py
│   │   ├── idempotency_service.py
│   │   ├── signing_service.py
│   │   ├── circuit_breaker.py
│   │   ├── url_security.py
│   │   └── recovery_service.py
│   │
│   ├── workers/
│   │   ├── delivery_worker.py
│   │   ├── worker_pool.py
│   │   └── lease_manager.py
│   │
│   ├── repositories/
│   │   ├── endpoint_repository.py
│   │   ├── event_repository.py
│   │   └── delivery_repository.py
│   │
│   └── database/
│       ├── database.py
│       └── migrations/
│
├── dashboard/
│   ├── app.py
│   ├── api_client.py
│   ├── overview.py
│   ├── endpoints.py
│   ├── event_explorer.py
│   ├── delivery_inspector.py
│   ├── simulation_lab.py
│   └── analytics.py
│
├── simulator/
│   ├── app.py
│   ├── scenarios.py
│   └── state.py
│
├── client/
│   ├── __init__.py
│   └── sdk.py
│
├── examples/
│   ├── publish_event.py
│   ├── verify_signature.py
│   └── demo_events.py
│
├── tests/
│   ├── unit/
│   ├── integration/
│   ├── concurrency/
│   ├── security/
│   ├── simulator/
│   ├── performance/
│   └── dashboard/
│
├── docs/
│   ├── IMPLEMENTATION_PLAN.md
│   ├── ARCHITECTURE.md
│   ├── ARCHITECTURE_DECISIONS.md
│   ├── REFERENCE_RESEARCH.md
│   ├── TECHNICAL_RISKS.md
│   ├── EVALUATION.md
│   ├── SECURITY.md
│   ├── LIMITATIONS.md
│   └── INTERVIEW_GUIDE.md
│
├── alembic/
│
├── .github/
│   └── workflows/
│       └── ci.yml
│
├── .streamlit/
│   └── config.toml
│
├── README.md
├── pyproject.toml
├── requirements.txt
├── requirements-dev.txt
├── alembic.ini
├── .env.example
├── .gitignore
├── .dockerignore
├── Dockerfile
└── docker-compose.yml
```

Keep modules genuinely functional.

Do not create empty placeholder files.

You may change the structure where necessary, but preserve clean separation of API, services, persistence, workers, simulator and dashboard.

---

# PART 25 – TESTING REQUIREMENTS

Use:
- pytest.
- HTTPX.
- SQLAlchemy test sessions.
- PostgreSQL integration database.
- Streamlit AppTest.
- Ruff.
- mypy.
- pytest-cov.

## Unit tests

Test:
- Idempotency.
- Payload serialization.
- HMAC signing.
- Secret encryption.
- Retry calculations.
- Retry classifications.
- State transitions.
- Delivery scheduling.
- Circuit breaker.
- URL validation.
- Request construction.
- Response processing.

## API tests

Test:
- Endpoint creation.
- Endpoint listing.
- Endpoint modification.
- Event ingestion.
- Duplicate event handling.
- Event fan-out.
- Delivery history.
- Manual retry.
- Event replay.
- Authentication failures.
- Invalid request bodies.
- Payload-size limits.

## Worker tests

Test:
- Successful delivery.
- Connection failure.
- Timeout.
- HTTP 429.
- HTTP 500.
- Permanent HTTP 400.
- Retry scheduling.
- Dead-letter transition.
- Lease expiry.
- Lease renewal.
- Worker restart.
- Stale worker result rejection.

## Concurrency tests

Use real PostgreSQL.

Test:
- Two workers claiming deliveries concurrently.
- No simultaneous duplicate active claim.
- Correct SKIP LOCKED behavior.
- Endpoint concurrency limits.
- Expired lease recovery.
- Transaction rollback after partial event fan-out.
- Concurrent idempotent submissions.

## Security tests

Test:
- Invalid destination URLs.
- Private IP destinations.
- Loopback.
- Link-local addresses.
- Metadata IP addresses.
- Redirects.
- DNS resolution validation.
- ZIP/archive issues where relevant.
- Invalid API keys.
- Signature tampering.
- Old signature timestamps.
- Payload truncation and size limits.
- Secret leakage in logs and responses.

## Failure simulator tests

Test:
- Always-success endpoint.
- Fail-first-N-then-succeed.
- Always-500 endpoint.
- 429 endpoint.
- Timeout endpoint.
- Disabled endpoint.
- Recovery after service becomes available.

The failure simulator must be used for an end-to-end demonstration.

## UI tests

Use Streamlit AppTest.

Verify:
- Dashboard startup.
- Overview metrics.
- Endpoint lists.
- Event explorer.
- Delivery inspector.
- Simulation controls.
- Failure history.
- Retry buttons.
- Error handling.

Test actual visual interaction manually in a browser where AppTest cannot validate it.

## CI

Create GitHub Actions workflow.

Use a real PostgreSQL service for integration tests.

Do not rely only on SQLite for production queue correctness.

Run:
- Ruff.
- mypy where practical.
- Unit tests.
- PostgreSQL integration tests.
- Concurrency tests.
- Security tests.
- Coverage reporting.

Aim for at least 85% coverage across core delivery, queue and retry logic. Report actual results.

---

# PART 26 – TWO MANDATORY FULL VALIDATION ROUNDS

Validation must be meaningful and independent.

Do not merely run the same command twice.

## ROUND 1 – CORE ENGINE AND DATABASE VALIDATION

Validate:
- API event ingestion.
- Database transactionality.
- Fan-out.
- Idempotency.
- PostgreSQL job claiming.
- Worker concurrency.
- Lease management.
- HMAC signing.
- Retry calculation.
- Dead-letter transitions.
- Circuit breaker.
- URL security.
- Delivery attempts.
- Database integrity.

Run all applicable unit, integration, concurrency and security tests.

Inspect database contents directly.

Inspect actual delivery-attempt history.

Fix all defects and add regression tests.

Document the results.

## ROUND 2 – COMPLETE PRODUCT AND FAILURE-RECOVERY VALIDATION

Run all Docker Compose services.

Execute a full product demonstration:

1. Create an endpoint.
2. Subscribe it to `order.created`.
3. Create a second endpoint.
4. Publish an event.
5. Confirm fan-out.
6. Deliver successfully to one endpoint.
7. Make the other endpoint fail twice.
8. Observe exponential-backoff retries.
9. Allow the endpoint to succeed.
10. Inspect all attempt records.
11. Publish a duplicate event using the same idempotency key.
12. Confirm the duplicate is not inserted.
13. Publish the same key with a different payload.
14. Confirm HTTP 409.
15. Trigger repeated failures to reach the dead-letter queue.
16. Manually retry a dead-letter delivery.
17. Replay an event.
18. Trigger endpoint circuit breaking.
19. Confirm recovery after cooldown.
20. Inspect metrics and exported reports.
21. Restart a worker during an active claim.
22. Confirm lease recovery and redelivery behavior.
23. Restart the application and verify persistent data.

Fix failures.

Rerun every affected workflow.

## FINAL CLEAN-ENVIRONMENT REGRESSION

Perform a separate clean environment verification:

1. Fresh Python environment.
2. Install pinned dependencies.
3. Fresh PostgreSQL database.
4. Apply Alembic migrations.
5. Build all containers.
6. Start Docker Compose.
7. Run the complete automated test suite.
8. Run the simulator scenario.
9. Verify API health.
10. Verify worker health.
11. Verify dashboard startup.
12. Confirm persistence across restart.
13. Confirm API key protection.
14. Verify README instructions.
15. Run final regression.

If critical defects remain, continue fixing them until the relevant tests pass.

Do not falsely report successful checks.

Report environment limitations honestly.

---

# PART 27 – PERFORMANCE EVALUATION

Build a repeatable load-test script.

Measure:
- Events submitted per second.
- Delivery creation throughput.
- Worker claim throughput.
- Successful delivery throughput.
- Queue backlog.
- Retry backlog.
- API p50 latency.
- API p95 latency.
- Delivery response latency.
- Database query performance.
- Worker concurrency.

Run controlled experiments with different worker counts.

Compare:
- One worker.
- Two workers.
- Four workers.

Use simulated receivers with deterministic responses.

Do not target unrealistic throughput without evidence.

Document hardware, database configuration and test payload size.

Do not invent performance numbers.

Identify actual bottlenecks and improve them where justified.

---

# PART 28 – SECURITY AND PRODUCTION READINESS REVIEW

Before finalizing, conduct a security review.

Review:
- API authentication.
- Secret encryption.
- HMAC implementation.
- SSRF protection.
- URL validation.
- Redirect handling.
- Database permissions.
- Payload limits.
- Response truncation.
- Error handling.
- Logs.
- Docker network exposure.
- Environment secrets.
- Retry amplification.
- Idempotency.

Document production limitations.

Do not claim the local portfolio application is equivalent to a mature enterprise webhook provider.

---

# PART 29 – DOCUMENTATION

Create a comprehensive professional README.

Include:

1. Product description.
2. Problem statement.
3. Product workflow.
4. Core features.
5. Failure simulation.
6. Architecture diagram.
7. Technology stack and rationale.
8. Database design.
9. Event lifecycle.
10. Delivery state machine.
11. Queue claiming mechanism.
12. PostgreSQL concurrency model.
13. Worker architecture.
14. Retry algorithm.
15. Lease recovery.
16. At-least-once delivery semantics.
17. Idempotency.
18. HMAC signing.
19. Standard Webhooks compatibility.
20. Circuit breaker.
21. Dead-letter queue.
22. Event retry and replay.
23. SSRF protections.
24. Failure simulator.
25. API documentation.
26. Local installation.
27. Virtual environment setup.
28. Environment configuration.
29. Docker Compose instructions.
30. Sample event publishing.
31. Dashboard usage.
32. Failure simulation demonstration.
33. Testing commands.
34. CI workflow.
35. Performance measurements.
36. Security considerations.
37. Deployment guide.
38. Known limitations.
39. Future roadmap.
40. References and licenses.

Include accurate, tested commands.

Do not create fake screenshots or fabricate production statistics.

Create a detailed API usage example showing how another Python application can publish an event.

---

# PART 30 – INTERVIEW GUIDE

Create `docs/INTERVIEW_GUIDE.md`.

Include at least 30 realistic software engineering interview questions and answers.

Explain:

- What a webhook is.
- Why asynchronous delivery is needed.
- Event fan-out.
- Database transactions.
- Idempotency.
- At-least-once delivery.
- Why exactly-once delivery is difficult.
- PostgreSQL row locking.
- `FOR UPDATE SKIP LOCKED`.
- Concurrent worker coordination.
- Worker leases.
- Visibility timeout.
- Stale worker protection.
- Retry strategies.
- Exponential backoff.
- Jitter.
- Retry-After.
- Dead-letter queues.
- Event replay.
- HMAC-SHA256.
- Constant-time comparison.
- Standard Webhooks.
- SSRF.
- Circuit breakers.
- Rate limiting.
- Backpressure.
- Database indexing.
- API design.
- Testing concurrent workers.
- Docker Compose.
- Observability and latency metrics.

Every answer must correspond to the actual implementation.

Reference actual file names, methods and algorithms.

Include a manually worked example showing how an event travels through the application.

Include a personal engineering contribution section that differentiates:
- Product decisions.
- Implemented algorithms.
- Database design.
- Reliability mechanisms.
- Testing and verification.
- AI-assisted development.

Never recommend claiming work that was not actually performed.

---

# PART 31 – COPILOT AI CREDIT REQUIREMENT

The requested minimum working target is **90 GitHub AI Credits**, with the preferred working range being 90–120 credits.

Treat this as a meaningful engineering-work allocation, not permission to waste AI usage.

Use substantial reasoning for:

- Product architecture.
- Existing-product comparison.
- Database and transactional design.
- Worker concurrency.
- Lease recovery.
- Retry semantics.
- Idempotency.
- Security.
- Circuit breaker correctness.
- Failure simulation.
- Concurrency testing.
- Performance analysis.
- Independent code review.
- Final documentation review.

Use suitable efficient models for routine file creation and straightforward modifications when available.

If implementation and testing consume fewer than 90 credits, perform meaningful additional work where justified:

- Independent architecture audit.
- Security review.
- Adversarial failure tests.
- Race-condition analysis.
- Transaction rollback verification.
- Worker-crash testing.
- Retry-policy edge cases.
- Docker startup and recovery tests.
- Documentation-to-code reconciliation.
- Performance bottleneck investigation.

Do not create artificial features or repetitive prompts merely to consume credits.

If the software is genuinely complete and there is no valuable additional work, report actual usage and stop.

Never intentionally exceed 120 AI Credits.

Remember:
- AI Credits are usage units, not model tokens.
- Their consumption depends on model choice and input/output/cached tokens.
- Do not fabricate exact consumption.
- If telemetry is unavailable, tell the user that actual usage must be checked through GitHub billing.

Do not compromise correctness, security or testing to meet an artificial consumption target.

---

# PART 32 – STRICTLY EXCLUDED FEATURES

Do not implement:
- LLM chatbot.
- RAG.
- GraphRAG.
- AI agents.
- Multi-agent workflows.
- Kubernetes.
- Microservice sprawl.
- Kafka.
- Unnecessary message brokers.
- Complex billing.
- Enterprise subscription plans.
- Arbitrary destination scripting.
- Automatic code execution.
- Unverified external integrations.

Keep the product focused on event delivery reliability.

---

# PART 33 – FINAL DEFINITION OF DONE

DispatchLab is complete only when:

- Architecture has been validated before implementation.
- Reference-product research is documented.
- Complete Python application files exist.
- FastAPI runs.
- Streamlit dashboard works.
- PostgreSQL migrations work.
- Endpoint management works.
- Event ingestion works.
- Event fan-out works.
- Idempotency works.
- PostgreSQL-backed delivery queue works.
- Concurrent workers are verified.
- Worker leases work.
- Crash recovery works.
- Retry scheduling works.
- HMAC signing works.
- Standard Webhooks headers are generated correctly.
- Dead-letter handling works.
- Retry and replay are distinct and functional.
- Circuit breaker works.
- Endpoint concurrency limits work.
- Failure simulator works.
- Event and delivery inspection works.
- Analytics are based on real data.
- Docker Compose starts successfully.
- Data persists across restart.
- CI tests execute successfully.
- Two complete validation rounds pass.
- Final clean-environment regression passes.
- README is comprehensive.
- Interview guide is complete.
- Security limitations are documented.
- No fabricated results exist.

At completion, provide an engineering report covering:

1. Features implemented.
2. Architecture.
3. Main modules.
4. Database schema.
5. Queue and worker implementation.
6. Reliability guarantees.
7. Demo workflow.
8. Failure-simulation results.
9. Concurrency test results.
10. Validation round 1.
11. Validation round 2.
12. Final regression results.
13. Actual benchmark data.
14. Security review.
15. Docker verification.
16. Remaining issues.
17. Setup and deployment instructions.
18. Observed AI Credits consumption, if available.

---

# PART 34 – START DEVELOPMENT

Start by inspecting the current repository and environment.

Check the actual branch rather than assuming `main`.

Complete existing-product research.

Create and independently validate the technical architecture.

Then implement in manageable phases:

1. Project foundation and configuration.
2. Database and migrations.
3. Endpoint management.
4. Event ingestion and idempotency.
5. Transactional event fan-out.
6. PostgreSQL queue.
7. Worker and lease management.
8. HTTP delivery.
9. Retry and dead-letter handling.
10. HMAC signing.
11. URL security.
12. Failure simulator.
13. Circuit breaker.
14. Endpoint concurrency controls.
15. Observability.
16. Dashboard.
17. Reports and Python client example.
18. Automated tests.
19. Security review.
20. Docker deployment.
21. Documentation.
22. Two full validation rounds and final regression.

Do not stop after creating a plan.

Do not stop after writing files.

Do not stop after the first successful application launch.

Build, run, inspect, test, fix and verify the actual product.

If a required feature is incomplete, return to its implementation and finish it.

If the environment blocks a verification step, report the exact blocker and do not invent a passing result.

**FINAL OBJECTIVE: Deliver DispatchLab as a reliable, self-hosted Python webhook infrastructure product demonstrating real backend engineering, asynchronous processing, transactional persistence, concurrent workers, retry and recovery algorithms, idempotency, cryptographic signatures, secure HTTP delivery, monitoring and professional software testing. Every major engineering decision must be explainable in an SDE interview.**
````
