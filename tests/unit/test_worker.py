import httpx

from app.core.security import encrypt_secret, generate_endpoint_secret
from app.database.database import SessionLocal
from app.models.delivery import Delivery, DeliveryAttempt
from app.models.endpoint import Endpoint
from app.models.event import Event
from app.models.workspace import Workspace
from app.workers.delivery_worker import DeliveryWorker


def test_worker_delivers_successfully():
    with SessionLocal() as db:
        workspace = Workspace(name="Worker")
        db.add(workspace)
        db.flush()
        endpoint = Endpoint(
            workspace_id=workspace.id,
            name="Mock",
            url="http://localhost/webhooks",
            encrypted_secret=encrypt_secret(generate_endpoint_secret()),
            max_attempts=3,
            max_concurrent_deliveries=3,
        )
        db.add(endpoint)
        db.flush()
        event = Event(
            workspace_id=workspace.id,
            event_type="test.success",
            payload_json='{"event_type":"test.success","data":{}}',
            payload_raw=b'{"event_type":"test.success","data":{}}',
            payload_digest="test",
        )
        db.add(event)
        db.flush()
        delivery = Delivery(event_id=event.id, endpoint_id=endpoint.id, status="PENDING")
        db.add(delivery)
        db.commit()

    transport = httpx.MockTransport(lambda request: httpx.Response(200, text="ok", request=request))
    worker = DeliveryWorker(worker_id="test-worker", transport=transport)
    assert worker.process_one() is True

    with SessionLocal() as db:
        delivery = db.scalar(
            __import__("sqlalchemy").select(Delivery).where(Delivery.status == "SUCCEEDED")
        )
        attempt = db.scalar(__import__("sqlalchemy").select(DeliveryAttempt))
        assert delivery is not None
        assert attempt is not None
        assert attempt.http_status_code == 200
