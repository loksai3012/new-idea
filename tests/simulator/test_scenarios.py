from fastapi.testclient import TestClient

from simulator.app import app


def test_fail_twice_then_success():
    with TestClient(app) as client:
        client.post("/reset")
        client.post("/control", json={"scenario": "fail_first_n", "fail_count": 2})
        assert client.post("/webhooks", content=b"{}").status_code == 500
        assert client.post("/webhooks", content=b"{}").status_code == 500
        assert client.post("/webhooks", content=b"{}").status_code == 200
