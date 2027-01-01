# Technical Risks

| Risk | Mitigation | Remaining limitation |
|---|---|---|
| DNS rebinding | Resolve immediately before delivery and revalidate every attempt | Application DNS checks do not eliminate every public-network SSRF case |
| Worker crash | Lease expiry and recovery loop | An accepted HTTP request can be delivered twice if success is not recorded |
| Public URL delivery | HTTPS requirement and address blocklist | Network egress should enforce policy at infrastructure level |
| Retry storms | Jitter, endpoint concurrency, circuit breaker | No distributed token bucket in Version 1 |
| Secret exposure | Encrypted at rest, no secret in normal responses/logs | Key rotation and secret custody are operator responsibilities |
| Database saturation | Indexed queue query and bounded worker concurrency | No horizontal database sharding |
| Clock skew | Configurable signature timestamp tolerance | Receivers must synchronize clocks |
| Payload retention | Configurable response/retention limits | Payload storage grows until operator cleanup |
| Dashboard availability | API health checks and refresh | No WebSocket real-time infrastructure |
| Redirect confusion | Redirects disabled | Destination redirects must be configured directly |
