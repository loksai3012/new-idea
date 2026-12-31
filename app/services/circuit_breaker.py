from datetime import UTC, datetime, timedelta

from sqlalchemy.orm import Session

from app.models.endpoint import Endpoint


def record_failure(
    db: Session, endpoint: Endpoint, threshold: int = 5, cooldown: float = 60.0
) -> None:
    endpoint.failure_streak += 1
    if endpoint.failure_streak >= threshold:
        endpoint.circuit_state = "OPEN"
        endpoint.circuit_open_until = datetime.now(UTC) + timedelta(seconds=cooldown)
    db.commit()


def record_success(db: Session, endpoint: Endpoint) -> None:
    endpoint.failure_streak = 0
    endpoint.circuit_state = "CLOSED"
    endpoint.circuit_open_until = None
    db.commit()


def is_open(endpoint: Endpoint, now: datetime | None = None) -> bool:
    now = now or datetime.now(UTC)
    if endpoint.circuit_state != "OPEN":
        return False
    if endpoint.circuit_open_until is not None and endpoint.circuit_open_until <= now:
        endpoint.circuit_state = "HALF_OPEN"
        return False
    return True
