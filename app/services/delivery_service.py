from datetime import UTC, datetime

from sqlalchemy.orm import Session

from app.models.delivery import Delivery


def manual_retry(db: Session, delivery_id: str) -> Delivery:
    delivery = db.get(Delivery, delivery_id)
    if delivery is None:
        raise LookupError("Delivery not found")
    if delivery.status not in ("DEAD_LETTER", "PAUSED", "SUCCEEDED"):
        raise ValueError("Only dead-letter, paused or completed deliveries can be manually retried")
    delivery.status = "PENDING"
    delivery.available_at = datetime.now(UTC)
    delivery.completed_at = None
    delivery.last_error = None
    delivery.lease_token = None
    delivery.lease_owner = None
    delivery.lease_expires_at = None
    db.commit()
    db.refresh(delivery)
    return delivery
