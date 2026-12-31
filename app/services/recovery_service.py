from datetime import UTC, datetime, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.delivery import Delivery, DeliveryAttempt
from app.models.endpoint import Endpoint


def recover_expired_leases(db: Session) -> int:
    now = datetime.now(UTC)
    expired = db.scalars(
        select(Delivery)
        .where(Delivery.status == "PROCESSING", Delivery.lease_expires_at <= now)
        .with_for_update()
    ).all()
    recovered = 0
    for delivery in expired:
        db.execute(
            DeliveryAttempt.__table__.update()
            .where(
                DeliveryAttempt.delivery_id == delivery.id,
                DeliveryAttempt.completed_at.is_(None),
            )
            .values(
                completed_at=now,
                outcome="worker_lost",
                error_type="worker_lost",
                error_message="Worker lease expired",
            )
        )
        delivery.lease_token = None
        delivery.lease_owner = None
        delivery.lease_expires_at = None
        endpoint = db.get(Endpoint, delivery.endpoint_id)
        if endpoint and delivery.attempt_count >= endpoint.max_attempts:
            delivery.status = "DEAD_LETTER"
            delivery.last_error = "worker_lost: lease expired before completion"
            delivery.completed_at = now
        else:
            delivery.status = "RETRY_SCHEDULED"
            delivery.available_at = now + timedelta(seconds=2)
            delivery.last_error = "worker_lost: lease expired"
        recovered += 1
    db.commit()
    return recovered
