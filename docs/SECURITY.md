# Security Review

## Authentication

All event and management routes require `Authorization: Bearer <workspace API key>`. The key is configured only through environment variables and is not stored in browser code. Streamlit supplies it server-side to FastAPI.

## Signing

Endpoint secrets use cryptographically random 32-byte values encoded with `whsec_` Base64. Secrets are encrypted before database storage with Fernet. Each attempt uses a fresh timestamp and HMAC-SHA256 signature over `event_id.timestamp.raw_body`.

## SSRF

Destination validation:

- Requires HTTPS for normal destinations
- Allows HTTP only through an explicit development allowlist
- Rejects embedded credentials
- Resolves hostnames and validates every returned address
- Blocks loopback, private, link-local, reserved and multicast addresses
- Disables redirects
- Disables proxy inheritance

Production deployments should enforce network-level DNS and egress controls because application DNS validation cannot eliminate DNS rebinding in every infrastructure topology.

## Payload and response protections

API payloads are bounded by `DISPATCHLAB_PAYLOAD_LIMIT_BYTES`. Attempt response excerpts are limited to 1024 characters. HTTP clients have connection/read timeouts and do not follow redirects.

## Operational recommendations

- Keep PostgreSQL private and use least-privilege credentials.
- Rotate `DISPATCHLAB_SECRET_ENCRYPTION_KEY` carefully; existing secrets require migration if the key changes.
- Do not expose API or PostgreSQL ports publicly.
- Revoke the local API key if it is committed or displayed.
- Add network egress allowlists for destination hostnames.
- Apply database backups and payload retention policies.
