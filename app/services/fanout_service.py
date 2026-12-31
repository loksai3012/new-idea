from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.delivery import Delivery
from app.models.endpoint import Endpoint, EndpointSubscription
from app.models.event import Event


def create_fanout(
    db: Session, event: Event, replay_of_delivery_id: str | None = None
) -> list[Delivery]:
    endpoint_ids = db.scalars(
        select(EndpointSubscription.endpoint_id)
        .join(Endpoint, Endpoint.id == EndpointSubscription.endpoint_id)
        .where(
            EndpointSubscription.event_type == event.event_type,
            Endpoint.status == "ACTIVE",
            Endpoint.workspace_id == event.workspace_id,
        )
        .distinct()
    ).all()
    deliveries: list[Delivery] = []
    for endpoint_id in endpoint_ids:
        delivery = Delivery(
            event_id=event.id,
            endpoint_id=endpoint_id,
            status="PENDING",
            replay_of_delivery_id=replay_of_delivery_id,
        )
        db.add(delivery)
        deliveries.append(delivery)
    db.flush()
    return deliveries
