# DispatchLab Interview Guide

## 1. What is a webhook?

A webhook is an HTTP callback that sends event data to a configured receiver. DispatchLab stores the event, creates independent deliveries and sends signed HTTP POST requests.

## 2. Why deliver webhooks asynchronously?

Publisher latency and downstream failures would otherwise block the application. DispatchLab acknowledges after durable database fan-out and lets workers handle network I/O.

## 3. How does event fan-out work?

In `app/services/fanout_service.py`, subscriptions matching the event type create one delivery per active endpoint in the same transaction as the event.

## 4. Why persist before acknowledging?

`app/api/events.py` commits event, idempotency and deliveries together. The API does not return 202 unless that transaction succeeds.

## 5. What is at-least-once delivery?

An accepted event may be delivered more than once. The event ID remains stable so receivers can deduplicate side effects.

## 6. Why exactly once is difficult

The sender can crash after the receiver commits and before the sender records success. Distributed transactions across an application and HTTP destination are unavailable.

## 7. How does idempotency work?

The unique `(workspace_id, idempotency_key)` constraint is enforced by `IdempotencyRecord`. A matching digest reuses the event; a different digest returns 409.

## 8. How are concurrent idempotent submissions handled?

The uniqueness constraint handles races; `IntegrityError` is converted to a conflict and the transaction is rolled back.

## 9. What queue coordination is used?

`SELECT ... FOR UPDATE SKIP LOCKED` in `app/workers/delivery_worker.py` locks eligible deliveries and prevents workers from selecting the same row.

## 10. Why `SKIP LOCKED`?

It skips rows already claimed by another transaction, allowing workers to continue claiming independent work instead of waiting.

## 11. Why no transaction spans HTTP I/O?

The claim commits before `httpx` executes. Keeping network calls in a transaction would hold row locks and reduce availability.

## 12. How are claims unique?

Each claim transaction assigns a random lease token and owner before commit. Distinct PostgreSQL transactions claim distinct locked rows.

## 13. What is a lease?

A visibility timeout in `lease_token`, `lease_owner` and `lease_expires_at`. If the worker cannot complete it, recovery restores it after expiration.

## 14. How does stale-worker protection work?

`app/workers/delivery_worker.py` verifies that `delivery.lease_token` still equals the claimed token before recording a result.

## 15. How are expired leases recovered?

`app/services/recovery_service.py` finds expired processing rows, marks incomplete attempts `worker_lost`, and schedules or dead-letters them.

## 16. What retry strategy is used?

Full-jitter exponential backoff in `app/services/retry_service.py` caps `initial_delay * 2^(attempt-1)` and chooses uniformly within 0 and the cap.

## 17. Why use jitter?

Jitter prevents synchronized retry storms across multiple failing deliveries.

## 18. How is `Retry-After` handled?

The worker accepts integer seconds or HTTP-date values and schedules no sooner than the parsed retry time.

## 19. Which HTTP statuses retry?

408, 429 and 5xx retry. Connection and timeout failures retry. 2xx succeeds. Redirects and other 4xx fail permanently by default.

## 20. What is a dead letter?

A delivery that exhausted `max_attempts` or has a permanent failure is marked `DEAD_LETTER` while preserving event and attempt history.

## 21. Retry versus replay

Retry reuses the existing event and delivery. Replay creates new delivery rows and is linked through `replay_of_delivery_id`.

## 22. How are webhook signatures constructed?

The signed content is `webhook-id.webhook-timestamp.raw_body`; HMAC-SHA256 uses the per-endpoint secret.

## 23. Why sign raw bytes?

`Event.payload_raw` stores canonical serialized request bytes. Signing and HTTP transmission use the same bytes, avoiding JSON reserialization drift.

## 24. How does receiver verification prevent tampering?

Recompute HMAC and compare with `hmac.compare_digest`; reject old timestamps in production receivers.

## 25. What is SSRF?

Server-side request forgery uses a server's outbound access to reach private services. DispatchLab validates scheme, hostname, credentials and resolved IP ranges.

## 26. Why SSRF DNS checks are limited

DNS rebinding can change after validation. Public deployments require infrastructure DNS and egress controls.

## 27. How does the circuit breaker work?

Consecutive retryable failures open it. The open period blocks deliveries. A cooldown moves it to half-open and a successful probe closes it.

## 28. How is endpoint concurrency enforced?

Claims count `PROCESSING` deliveries for the endpoint while using endpoint rows and PostgreSQL locking, then stop at `max_concurrent_deliveries`.

## 29. What is backpressure?

Workers stop claiming at endpoint capacity, keep deliveries queued and prevent a failing endpoint from consuming unlimited request concurrency.

## 30. How should indexes be designed?

The queue needs status, available time and endpoint indexes. Events, deliveries and attempts are indexed for history and fan-out lookups.

## 31. How are database transactions scoped?

Ingestion, fan-out and idempotency share a transaction. Claim and attempt share a transaction. HTTP execution and completion are separate.

## 32. How are concurrent worker claims tested?

`tests/concurrency/test_claiming.py` starts two threads with independent sessions and verifies only one worker claims each of two rows.

## 33. How are worker crashes tested?

Expired lease fields can be set below current time and `recover_expired_leases` verifies abandoned attempt and delivery state.

## 34. How is deterministic retry testing done?

Random and time dependencies are inputs or direct functions, allowing tests to use fixed values.

## 35. How is observability implemented?

Delivery attempts store latency, status, outcome and retry time. Metrics count real delivery records and attempts.

## 36. How are secrets redacted?

Normal endpoint responses include a signing secret only at creation or rotation. Database and logs never print encrypted or plaintext secrets.

## 37. What happens to a replayed event?

A replay creates deliveries for selected endpoints and retains the original event ID and raw payload.

## 38. How do redirects behave?

HTTPX redirects are disabled, preventing destination redirect chains from escaping validated URLs.

## 39. How is Docker deployment structured?

Compose runs PostgreSQL, API, worker pool, simulator and dashboard. The API applies Alembic migrations before startup.

## 40. How is persistence verified?

PostgreSQL uses a named volume. Restarting containers preserves events and deliveries in `postgres_data`.

## Worked example

1. A publisher sends `order.created` with `Idempotency-Key: order-100`.
2. FastAPI canonicalizes and digest-checks the JSON.
3. The event, idempotency record and matching endpoint deliveries commit together.
4. A worker locks one row, changes it to processing and creates attempt 1.
5. HTTPX sends the canonical raw body with stable `webhook-id`.
6. The simulator returns 500, so the attempt is recorded and a jittered retry is scheduled.
7. The worker returns and later claims the row.
8. Attempt 2 succeeds and the delivery becomes `SUCCEEDED`.

## Personal engineering contribution

This implementation distinguishes product decisions, database transactions, PostgreSQL claim correctness, lease recovery, signing, at-least-once semantics, SSRF controls and independent validation. AI assistance was used to produce repetitive project scaffolding and tests; engineering decisions and implementation were inspected and run locally.
