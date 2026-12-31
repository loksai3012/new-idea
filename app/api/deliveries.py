from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.dependencies import require_api_key
from app.database.database import get_db
from app.models.delivery import Delivery, DeliveryAttempt
from app.services.delivery_service import manual_retry

router = APIRouter(
    prefix="/api/v1/deliveries", tags=["deliveries"], dependencies=[Depends(require_api_key)]
)


@router.get("")
def list_deliveries(
    status_filter: str | None = None,
    endpoint_id: str | None = None,
    limit: int = 50,
    offset: int = 0,
    db: Session = Depends(get_db),
):
    query = select(Delivery)
    if status_filter:
        query = query.where(Delivery.status == status_filter.upper())
    if endpoint_id:
        query = query.where(Delivery.endpoint_id == endpoint_id)
    deliveries = db.scalars(
        query.order_by(Delivery.created_at.desc()).offset(offset).limit(limit)
    ).all()
    return [delivery_json(item) for item in deliveries]


@router.get("/{delivery_id}")
def get_delivery(delivery_id: str, db: Session = Depends(get_db)):
    delivery = db.get(Delivery, delivery_id)
    if delivery is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Delivery not found")
    return delivery_json(delivery)


@router.get("/{delivery_id}/attempts")
def delivery_attempts(delivery_id: str, db: Session = Depends(get_db)):
    attempts = db.scalars(
        select(DeliveryAttempt)
        .where(DeliveryAttempt.delivery_id == delivery_id)
        .order_by(DeliveryAttempt.attempt_number)
    ).all()
    return [
        {
            "id": item.id,
            "attempt_number": item.attempt_number,
            "worker_id": item.worker_id,
            "started_at": item.started_at.isoformat(),
            "completed_at": item.completed_at.isoformat() if item.completed_at else None,
            "latency_ms": item.latency_ms,
            "http_status_code": item.http_status_code,
            "outcome": item.outcome,
            "error_type": item.error_type,
            "error_message": item.error_message,
            "response_excerpt": item.response_excerpt,
            "next_retry_at": item.next_retry_at.isoformat() if item.next_retry_at else None,
        }
        for item in attempts
    ]


@router.post("/{delivery_id}/retry")
def retry_delivery(delivery_id: str, db: Session = Depends(get_db)):
    try:
        delivery = manual_retry(db, delivery_id)
    except LookupError as exc:
        raise HTTPException(status.HTTP_404_NOT_FOUND, str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status.HTTP_409_CONFLICT, str(exc)) from exc
    return delivery_json(delivery)


def delivery_json(delivery: Delivery) -> dict:
    return {
        "id": delivery.id,
        "event_id": delivery.event_id,
        "endpoint_id": delivery.endpoint_id,
        "status": delivery.status,
        "attempt_count": delivery.attempt_count,
        "available_at": delivery.available_at.isoformat(),
        "last_error": delivery.last_error,
        "completed_at": delivery.completed_at.isoformat() if delivery.completed_at else None,
        "replay_of_delivery_id": delivery.replay_of_delivery_id,
    }
