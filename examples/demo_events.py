import httpx

BASE = "http://localhost:8000"
KEY = "change-me-local-api-key"
HEADERS = {"Authorization": f"Bearer {KEY}"}

with httpx.Client(headers=HEADERS) as client:
    endpoint = client.post(
        BASE + "/api/v1/endpoints",
        json={
            "name": "Local simulator",
            "url": "http://localhost:8001/webhooks",
            "event_types": ["order.created"],
            "max_attempts": 6,
            "initial_retry_delay": 1,
            "max_retry_delay": 20,
            "timeout_seconds": 10,
        },
    )
    endpoint.raise_for_status()
    print(endpoint.json())
    event = client.post(
        BASE + "/api/v1/events",
        json={"event_type": "order.created", "data": {"order_id": "ORD-DEMO"}},
        headers={**HEADERS, "Idempotency-Key": "demo-order-created"},
    )
    print(event.json())
