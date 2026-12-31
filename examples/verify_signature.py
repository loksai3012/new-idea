import base64
import hashlib
import hmac


def verify(event_id: str, timestamp: str, raw_body: bytes, header: str, whsec: str) -> bool:
    secret = base64.b64decode(whsec.removeprefix("whsec_"))
    expected = base64.b64encode(
        hmac.new(
            secret, f"{event_id}.{timestamp}".encode() + b"." + raw_body, hashlib.sha256
        ).digest()
    ).decode()
    return any(
        hmac.compare_digest(item.removeprefix("v1,"), expected)
        for item in header.split(" ")
        if item.startswith("v1,")
    )
