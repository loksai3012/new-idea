# Known Limitations

- DispatchLab is a single-workspace tool; it does not implement public enterprise multi-tenancy.
- PostgreSQL row locking provides correctness, not horizontal throughput beyond one database.
- Delivery guarantees are at-least-once.
- Replay creates a new delivery but is not a new event: the original webhook ID remains stable.
- Signature-secret rotation does not automatically replay old deliveries.
- DNS rebinding can only be partially mitigated by application-level resolution.
- The circuit breaker cooldown is configurable in code and should receive a dedicated API/configuration model in a later release.
- The dashboard relies on periodic API refresh.
- Worker heartbeats are represented in the worker model but production heartbeat maintenance must be extended beyond the first process.
- The Version 1 rate limit field is modeled but does not implement a complete token bucket.
