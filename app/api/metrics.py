from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.api.dependencies import require_api_key
from app.database.database import get_db
from app.models.delivery import Delivery, DeliveryAttempt
from app.models.endpoint import Endpoint
from app.models.event import Event

router = APIRouter(
    prefix="/api/v1/metrics", tags=["metrics"], dependencies=[Depends(require_api_key)]
)


@router.get("/overview")
def overview(db: Session = Depends(get_db)):
    counts = dict(
        db.execute(select(Delivery.status, func.count(Delivery.id)).group_by(Delivery.status)).all()
    )
    return {
        "events": db.scalar(select(func.count(Event.id))) or 0,
        "active_endpoints": db.scalar(
            select(func.count(Endpoint.id)).where(Endpoint.status == "ACTIVE")
        )
        or 0,
        "successful_deliveries": counts.get("SUCCEEDED", 0),
        "failed_deliveries": counts.get("DEAD_LETTER", 0),
        "pending_deliveries": counts.get("PENDING", 0),
        "processing_deliveries": counts.get("PROCESSING", 0),
        "retrying_deliveries": counts.get("RETRY_SCHEDULED", 0),
        "dead_letter_deliveries": counts.get("DEAD_LETTER", 0),
        "queue_depth": sum(counts.get(name, 0) for name in ("PENDING", "RETRY_SCHEDULED")),
    }


@router.get("/deliveries")
def delivery_metrics(db: Session = Depends(get_db)):
    total = db.scalar(select(func.count(DeliveryAttempt.id))) or 0
    successes = (
        db.scalar(
            select(func.count(DeliveryAttempt.id)).where(
                DeliveryAttempt.http_status_code.between(200, 299)
            )
        )
        or 0
    )
    average = db.scalar(select(func.avg(DeliveryAttempt.latency_ms))) or 0
    return {
        "attempt_count": total,
        "success_count": successes,
        "success_rate": round(successes / total, 4) if total else 0.0,
        "average_latency_ms": round(float(average), 2),
    }


@router.get("/endpoints")
def endpoint_metrics(db: Session = Depends(get_db)):
    endpoints = db.scalars(select(Endpoint)).all()
    result = []
    for endpoint in endpoints:
        total = (
            db.scalar(select(func.count(Delivery.id)).where(Delivery.endpoint_id == endpoint.id))
            or 0
        )
        succeeded = (
            db.scalar(
                select(func.count(Delivery.id)).where(
                    Delivery.endpoint_id == endpoint.id,
                    Delivery.status == "SUCCEEDED",
                )
            )
            or 0
        )
        result.append(
            {
                "id": endpoint.id,
                "name": endpoint.name,
                "status": endpoint.status,
                "circuit_state": endpoint.circuit_state,
                "success_rate": round(succeeded / total, 4) if total else 0.0,
            }
        )
    return result
