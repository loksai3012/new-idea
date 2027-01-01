import threading

from app.database.database import SessionLocal
from app.models.delivery import Delivery
from app.models.endpoint import Endpoint
from app.models.event import Event
from app.models.workspace import Workspace
from app.workers.delivery_worker import DeliveryWorker


def test_two_workers_claim_distinct_deliveries():
    with SessionLocal() as db:
        workspace = Workspace(name="Concurrency")
        db.add(workspace)
        db.flush()
        endpoint = Endpoint(
            workspace_id=workspace.id,
            name="Concurrency endpoint",
            url="http://localhost:8001/webhooks",
            encrypted_secret="unused",
            status="ACTIVE",
            max_attempts=3,
            max_concurrent_deliveries=3,
        )
        db.add(endpoint)
        db.flush()
        event = Event(
            workspace_id=workspace.id,
            event_type="test.concurrent",
            payload_json='{"event_type":"test.concurrent","data":{}}',
            payload_raw=b'{"event_type":"test.concurrent","data":{}}',
            payload_digest="test",
        )
        db.add(event)
        db.flush()
        deliveries = [
            Delivery(event_id=event.id, endpoint_id=endpoint.id, status="PENDING") for _ in range(2)
        ]
        db.add_all(deliveries)
        db.commit()
        ids = [item.id for item in deliveries]

    claims = []
    barrier = threading.Barrier(2)

    def claim(index):
        with SessionLocal() as db:
            barrier.wait()
            result = DeliveryWorker(worker_id=f"worker-{index}").claim_one(db)
            claims.append(result[0].id if result else None)

    threads = [threading.Thread(target=claim, args=(index,)) for index in range(2)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()

    assert len([item for item in claims if item]) == 2
    assert claims[0] != claims[1]
    assert set(claims).issubset(set(ids))
