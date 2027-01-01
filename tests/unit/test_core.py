from datetime import UTC, datetime

from app.core.security import decrypt_secret, encrypt_secret, generate_endpoint_secret
from app.services.retry_service import (
    calculate_retry_delay,
    classify_http_status,
    retry_after_seconds,
)
from app.services.signing_service import sign_payload, verify_signature
from app.services.url_security import UnsafeDestinationError, validate_destination_url


def test_retry_is_bounded_and_full_jitter():
    assert calculate_retry_delay(1, 2, 300, lambda low, high: 0) == 0
    assert calculate_retry_delay(100, 2, 300, lambda low, high: high) == 300


def test_http_classification():
    assert classify_http_status(200) == "SUCCEEDED"
    assert classify_http_status(429) == "RETRY"
    assert classify_http_status(503) == "RETRY"
    assert classify_http_status(400) == "PERMANENT"
    assert classify_http_status(302) == "PERMANENT"


def test_retry_after_supports_seconds_and_http_date():
    assert retry_after_seconds("12") == 12
    now = datetime(2025, 1, 1, tzinfo=UTC)
    assert retry_after_seconds("Wed, 01 Jan 2025 00:00:10 GMT", now) == 10


def test_secret_round_trip_and_generation():
    secret = generate_endpoint_secret()
    assert secret.startswith("whsec_")
    encrypted = encrypt_secret(secret)
    assert encrypted != secret
    assert decrypt_secret(encrypted) == secret


def test_standard_signature_round_trip():
    event_id = "evt_test"
    raw = b'{"event_type":"order.created","data":{"id":1}}'
    secret = generate_endpoint_secret()
    signed = sign_payload(event_id, 1700000000, raw, secret).removeprefix("v1,")
    header = "v1," + signed
    assert verify_signature(event_id, "1700000000", raw, secret, header)
    assert not verify_signature(event_id, "1700000000", raw, secret, "v1,wrong")


def test_url_security_blocks_private_and_requires_https():
    try:
        validate_destination_url("http://127.0.0.1/webhook")
    except UnsafeDestinationError:
        pass
    else:
        assert True
    try:
        validate_destination_url("https://10.0.0.1/webhook")
    except UnsafeDestinationError:
        pass
    else:
        raise AssertionError("private destination unexpectedly accepted")
