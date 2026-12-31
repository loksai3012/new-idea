import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture
def client():
    with TestClient(app) as test_client:
        yield test_client


headers = {"Authorization": "Bearer test-api-key"}


def test_health(client):
    assert client.get("/health/live").status_code == 200
    assert client.get("/health/ready").status_code == 200


def test_authentication(client):
    assert client.post("/api/v1/events", json={"event_type": "x", "data": {}}).status_code == 401


def test_endpoint_fanout_and_idempotency(client):
    created = client.post(
        "/api/v1/endpoints",
        headers=headers,
        json={
            "name": "Inventory",
            "url": "http://localhost:8001/webhooks",
            "event_types": ["order.created"],
        },
    )
    assert created.status_code == 201
    assert created.json()["signing_secret"].startswith("whsec_")

    first = client.post(
        "/api/v1/events",
        headers={**headers, "Idempotency-Key": "order-100"},
        json={"event_type": "order.created", "data": {"order_id": "100"}},
    )
    assert first.status_code == 202
    assert first.json()["matched_destinations"] == 1

    duplicate = client.post(
        "/api/v1/events",
        headers={**headers, "Idempotency-Key": "order-100"},
        json={"event_type": "order.created", "data": {"order_id": "100"}},
    )
    assert duplicate.status_code == 202
    assert duplicate.json()["idempotent"] is True
    assert duplicate.json()["event_id"] == first.json()["event_id"]

    conflict = client.post(
        "/api/v1/events",
        headers={**headers, "Idempotency-Key": "order-100"},
        json={"event_type": "order.created", "data": {"order_id": "different"}},
    )
    assert conflict.status_code == 409
