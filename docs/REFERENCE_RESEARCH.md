# Reference Product Research

## Svix

- **Purpose:** Hosted and open-source webhook delivery platform.
- **Relevant features:** Event and attempt persistence, per-endpoint secrets, HMAC signatures, retries, replay and endpoint rotation.
- **Concepts learned:** A stable message ID, fresh attempt timestamp and raw-payload signing; at-least-once delivery; manually retryable dead letters.
- **Incorporated:** Standard Webhooks headers, stable event IDs, append-only attempts and replay.
- **Excluded:** Svix portal infrastructure, multi-tenancy, enterprise scaling and managed endpoint discovery.
- **References:** https://github.com/svix/svix-webhooks, https://docs.svix.com/

## Hookdeck

- **Purpose:** Webhook event gateway for inspection and retry/replay operations.
- **Relevant features:** Event history, destination monitoring, retry rules and replay.
- **Concepts learned:** Retry and replay are different operations; replay creates a new delivery lineage.
- **Incorporated:** Separate delivery retry and event replay APIs, audit history and failure timeline.
- **Excluded:** Hosted ingress infrastructure and third-party transformations.
- **Reference:** https://hookdeck.com/docs

## Convoy

- **Purpose:** Open-source webhook gateway.
- **Relevant features:** Event fan-out, endpoint management, retries, rate limiting and circuit breaking.
- **Concepts learned:** Endpoint-local failure isolation and configurable delivery limits.
- **Incorporated:** Independent endpoint deliveries, endpoint concurrency and circuit state.
- **Excluded:** External queue dependencies and enterprise routing features.
- **Reference:** https://github.com/frain-dev/convoy

## Temporal

- **Purpose:** Durable workflow execution platform.
- **Relevant features:** Durable retries, task lifecycle and worker visibility.
- **Concepts learned:** Visibility timeouts, durable state transitions and stale-task protection.
- **Incorporated:** Database lease/visibility timeout equivalent and replayable state.
- **Excluded:** Temporal runtime and workflow DSL.
- **References:** https://docs.temporal.io/

## RQ

- **Purpose:** Redis-backed Python job queue.
- **Relevant features:** Worker lifecycle and job acknowledgement.
- **Concepts learned:** Claim, execute, ack and requeue responsibilities.
- **Incorporated:** Worker heartbeat and explicit result acknowledgement.
- **Excluded:** Redis and RQ itself because PostgreSQL is the required durable queue.
- **Reference:** https://python-rq.org/

## Celery

- **Purpose:** Distributed Python task queue.
- **Relevant features:** Worker pools, scheduling, acknowledgements and retries.
- **Concepts learned:** Separate acknowledgment from execution and repeatable worker retry policy.
- **Incorporated:** Independent worker threads and explicit retry scheduling.
- **Excluded:** Celery broker and Celery Beat dependencies.
