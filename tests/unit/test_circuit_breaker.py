from datetime import UTC, datetime, timedelta

from app.models.endpoint import Endpoint
from app.services.circuit_breaker import is_open


def test_circuit_transitions_to_half_open_after_cooldown():
    endpoint = Endpoint(
        workspace_id="ws",
        name="CB",
        url="https://example.com",
        encrypted_secret="secret",
        circuit_state="OPEN",
        circuit_open_until=datetime.now(UTC) - timedelta(seconds=1),
        failure_streak=5,
    )
    assert is_open(endpoint) is False
    assert endpoint.circuit_state == "HALF_OPEN"
