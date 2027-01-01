import random
from datetime import UTC, datetime, timedelta
from email.utils import parsedate_to_datetime


def calculate_retry_delay(
    attempt_number: int,
    initial_delay: float,
    max_delay: float,
    random_fn=random.uniform,
) -> float:
    cap = min(max_delay, initial_delay * (2 ** max(0, attempt_number - 1)))
    return random_fn(0.0, cap)


def classify_http_status(status_code: int) -> str:
    if 200 <= status_code < 300:
        return "SUCCEEDED"
    if status_code in (408, 429) or 500 <= status_code < 600:
        return "RETRY"
    if 300 <= status_code < 400 or 400 <= status_code < 500:
        return "PERMANENT"
    return "PERMANENT"


def retry_after_seconds(value: str | None, now: datetime | None = None) -> float | None:
    if not value:
        return None
    value = value.strip()
    try:
        return max(0.0, float(value))
    except ValueError:
        try:
            parsed = parsedate_to_datetime(value)
            if parsed.tzinfo is None:
                parsed = parsed.replace(tzinfo=UTC)
            return max(0.0, (parsed - (now or datetime.now(UTC))).total_seconds())
        except (TypeError, ValueError):
            return None


def next_retry_time(delay: float) -> datetime:
    return datetime.now(UTC) + timedelta(seconds=delay)
