import json
from datetime import datetime

from fastapi import APIRouter, Depends, Header, HTTPException, Request, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.api.dependencies import require_api_key
from app.core.config import get_settings
from app.core.security import stable_payload_digest
from app.database.database import get_db
from app.models.delivery import AuditLog, Delivery
from app.models.event import Event, IdempotencyRecord
from app.models.workspace import Workspace
from app.services.fanout_service import create_fanout
from app.services.idempotency_service import find_idempotent

router = APIRouter(prefix="/api/v1", tags=["events"], dependencies=[Depends(require_api_key)])


def workspace(db: Session) -> Workspace:
    result = db.scalar(select(Workspace).limit(1))
    if result is None:
        raise HTTPException(status.HTTP_503_SERVICE_UNAVAILABLE, "Workspace is not initialized")
    return result


@router.post("/events", status_code=status.HTTP_202_ACCEPTED)
async def ingest_event(
    request: Request,
    idempotency_key: str | None = Header(default=None, alias="Idempotency-Key"),
    db: Session = Depends(get_db),
):
    raw = await request.body()
    if len(raw) > get_settings().payload_limit_bytes:
        raise HTTPException(status.HTTP_413_REQUEST_ENTITY_TOO_LARGE, "Payload exceeds size limit")
    try:
        payload = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Request body must be valid JSON") from exc
    if not isinstance(payload, dict):
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_ENTITY, "Payload must be a JSON object")
    event_type = payload.get("event_type")
    data = payload.get("data")
    if not isinstance(event_type, str) or not event_type.strip():
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_ENTITY, "event_type is required")
    if not isinstance(data, dict):
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_ENTITY, "data must be a JSON object")
    scheduled_at = payload.get("scheduled_at")
    scheduled = None
    if scheduled_at:
        try:
            scheduled = datetime.fromisoformat(str(scheduled_at).replace("Z", "+00:00"))
        except ValueError as exc:
            raise HTTPException(
                status.HTTP_422_UNPROCESSABLE_ENTITY, "scheduled_at is invalid"
            ) from exc

    canonical = json.dumps(
        payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False
    ).encode()
    digest = stable_payload_digest(canonical)
    ws = workspace(db)
    if idempotency_key:
        existing_record = find_idempotent(db, ws.id, idempotency_key)
        if existing_record:
            if existing_record.payload_digest != digest:
                raise HTTPException(
                    status.HTTP_409_CONFLICT, "Idempotency key reused with a different payload"
                )
            existing = db.get(Event, existing_record.event_id)
            deliveries = db.scalars(select(Delivery).where(Delivery.event_id == existing.id)).all()
            return {
                "event_id": existing.id,
                "status": "accepted",
                "matched_destinations": len(deliveries),
                "delivery_ids": [item.id for item in deliveries],
                "idempotent": True,
            }

    event = Event(
        workspace_id=ws.id,
        event_type=event_type,
        payload_json=json.dumps(payload, ensure_ascii=False),
        payload_raw=canonical,
        payload_digest=digest,
        idempotency_key=idempotency_key,
        scheduled_at=scheduled,
    )
    db.add(event)
    db.flush()
    deliveries = create_fanout(db, event)
    if idempotency_key:
        db.add(
            IdempotencyRecord(
                workspace_id=ws.id,
                idempotency_key=idempotency_key,
                payload_digest=digest,
                event_id=event.id,
            )
        )
    db.add(
        AuditLog(
            workspace_id=ws.id,
            action="event.ingested",
            resource_type="event",
            resource_id=event.id,
            metadata_json=json.dumps({"event_type": event_type, "deliveries": len(deliveries)}),
        )
    )
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status.HTTP_409_CONFLICT, "Concurrent idempotency submission conflict"
        ) from exc
    db.refresh(event)
    return {
        "event_id": event.id,
        "status": "accepted",
        "matched_destinations": len(deliveries),
        "delivery_ids": [item.id for item in deliveries],
        "idempotent": False,
    }


@router.get("/events")
def list_events(limit: int = 50, offset: int = 0, db: Session = Depends(get_db)):
    ws = workspace(db)
    events = db.scalars(
        select(Event)
        .where(Event.workspace_id == ws.id)
        .order_by(Event.created_at.desc())
        .offset(offset)
        .limit(limit)
    ).all()
    return [
        {
            "id": item.id,
            "event_type": item.event_type,
            "payload": json.loads(item.payload_json),
            "created_at": item.created_at.isoformat(),
            "scheduled_at": item.scheduled_at.isoformat() if item.scheduled_at else None,
        }
        for item in events
    ]


@router.get("/events/{event_id}")
def get_event(event_id: str, db: Session = Depends(get_db)):
    event = db.get(Event, event_id)
    if event is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Event not found")
    deliveries = db.scalars(select(Delivery).where(Delivery.event_id == event.id)).all()
    return {
        "id": event.id,
        "event_type": event.event_type,
        "payload": json.loads(item_payload(event.payload_json)),
        "created_at": event.created_at.isoformat(),
        "deliveries": [
            {
                "id": item.id,
                "endpoint_id": item.endpoint_id,
                "status": item.status,
                "attempt_count": item.attempt_count,
            }
            for item in deliveries
        ],
    }


def item_payload(value: str) -> str:
    return value


@router.post("/events/{event_id}/replay")
def replay_event(
    event_id: str,
    payload: dict,
    db: Session = Depends(get_db),
):
    event = db.get(Event, event_id)
    if event is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Event not found")
    endpoint_ids = payload.get("endpoint_ids")
    ws = workspace(db)
    delivery_ids: list[str] = []
    for endpoint_id in endpoint_ids or []:
        delivery = Delivery(
            event_id=event.id,
            endpoint_id=endpoint_id,
            status="PENDING",
        )
        db.add(delivery)
        db.flush()
        delivery_ids.append(delivery.id)
    db.add(
        AuditLog(
            workspace_id=ws.id,
            action="event.replayed",
            resource_type="event",
            resource_id=event.id,
            metadata_json=json.dumps(
                {"endpoint_ids": endpoint_ids or [], "deliveries": delivery_ids}
            ),
        )
    )
    db.commit()
    return {"event_id": event.id, "delivery_ids": delivery_ids, "status": "accepted"}
