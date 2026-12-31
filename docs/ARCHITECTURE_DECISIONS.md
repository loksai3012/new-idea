# Architecture Decisions

| Decision | Choice | Reason |
|---|---|---|
| Queue | PostgreSQL rows | Provides durable state, transactions and row locking without a separate broker. |
| Claim | `FOR UPDATE SKIP LOCKED` | Allows independent workers to claim distinct work atomically. |
| Workers | Python thread pool | Suitable for a self-hosted portfolio process with independent SQLAlchemy sessions. |
| Database | SQLAlchemy 2 + Alembic | Explicit ORM models and repeatable schema migrations. |
| API | FastAPI | Typed request validation and OpenAPI support. |
| Dashboard | Streamlit | Python-only operational UI. |
| HTTP | HTTPX | Timeout, redirect and transport control suitable for test injection. |
| Signing | Standard Webhooks HMAC-SHA256 | Stable event ID and fresh timestamp/signature while retaining interoperability. |
| Secrets | Fernet encryption | Recoverable application-level encryption using an environment key. |
| Deployment | Docker Compose | Runs API, workers, database, simulator and dashboard together. |
| Multi-tenancy | One workspace | Matches the Version 1 security and operational model. |

PostgreSQL is intentionally the source of truth even though external queues can provide higher throughput. The implementation favors correctness, testability and interviewable concurrency behavior over distributed scale.
