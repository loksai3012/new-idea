import base64
import hashlib
import hmac
from datetime import UTC, datetime


def decode_whsec(secret: str) -> bytes:
    if secret.startswith("whsec_"):
        secret = secret.removeprefix("whsec_")
    return base64.b64decode(secret)


def sign_payload(event_id: str, timestamp: int, raw_body: bytes, secret: str) -> str:
    signed = f"{event_id}.{timestamp}".encode() + b"." + raw_body
    signature = hmac.new(decode_whsec(secret), signed, hashlib.sha256).digest()
    return "v1," + base64.b64encode(signature).decode()


def standard_headers(
    event_id: str, raw_body: bytes, secret: str, now: datetime | None = None
) -> dict[str, str]:
    timestamp = int((now or datetime.now(UTC)).timestamp())
    signature = sign_payload(event_id, timestamp, raw_body, secret)
    return {
        "webhook-id": event_id,
        "webhook-timestamp": str(timestamp),
        "webhook-signature": signature,
        "Content-Type": "application/json",
    }


def verify_signature(
    event_id: str,
    timestamp: str,
    raw_body: bytes,
    secret: str,
    header: str,
) -> bool:
    expected = sign_payload(event_id, int(timestamp), raw_body, secret).removeprefix("v1,")
    for item in header.split(" "):
        if item.startswith("v1,"):
            candidate = item.removeprefix("v1,")
            if hmac.compare_digest(candidate, expected):
                return True
    return False
