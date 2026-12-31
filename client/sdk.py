import httpx


class DispatchLabClient:
    def __init__(self, base_url: str, api_key: str, timeout: float = 10.0):
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key
        self.timeout = timeout

    def publish(self, event_type: str, data: dict, idempotency_key: str | None = None) -> dict:
        headers = {"Authorization": f"Bearer {self.api_key}"}
        if idempotency_key:
            headers["Idempotency-Key"] = idempotency_key
        response = httpx.post(
            f"{self.base_url}/api/v1/events",
            json={"event_type": event_type, "data": data},
            headers=headers,
            timeout=self.timeout,
        )
        response.raise_for_status()
        return response.json()
