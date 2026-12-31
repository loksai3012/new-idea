from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.dependencies import require_api_key
from app.core.security import encrypt_secret, generate_endpoint_secret
from app.database.database import get_db
from app.models.endpoint import Endpoint, EndpointSubscription
from app.services.url_security import UnsafeDestinationError, validate_destination_url

router = APIRouter(
    prefix="/api/v1/endpoints", tags=["endpoints"], dependencies=[Depends(require_api_key)]
)


def first_workspace(db: Session) -> str:
    from app.models.workspace import Workspace

    workspace = db.scalar(select(Workspace).limit(1))
    if workspace is None:
        raise HTTPException(status.HTTP_503_SERVICE_UNAVAILABLE, "Workspace is not initialized")
    return workspace.id


@router.post("", status_code=status.HTTP_201_CREATED)
def create_endpoint(payload: dict, db: Session = Depends(get_db)):
    required = {"name", "url", "event_types"}
    if not required.issubset(payload):
        raise HTTPException(
            status.HTTP_422_UNPROCESSABLE_ENTITY, "name, url and event_types are required"
        )
    try:
        validate_destination_url(payload["url"])
    except UnsafeDestinationError as exc:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, str(exc)) from exc
    secret = generate_endpoint_secret()
    endpoint = Endpoint(
        workspace_id=first_workspace(db),
        name=payload["name"],
        url=payload["url"],
        encrypted_secret=encrypt_secret(secret),
        max_attempts=int(payload.get("max_attempts", 6)),
        initial_retry_delay=float(payload.get("initial_retry_delay", 2)),
        max_retry_delay=float(payload.get("max_retry_delay", 300)),
        timeout_seconds=float(payload.get("timeout_seconds", 10)),
        max_concurrent_deliveries=int(payload.get("max_concurrent_deliveries", 3)),
        rate_limit_per_second=payload.get("rate_limit_per_second"),
    )
    db.add(endpoint)
    db.flush()
    for event_type in payload["event_types"]:
        db.add(EndpointSubscription(endpoint_id=endpoint.id, event_type=event_type))
    db.commit()
    db.refresh(endpoint)
    return endpoint_response(endpoint, db, secret)


@router.get("")
def list_endpoints(db: Session = Depends(get_db)):
    endpoints = db.scalars(select(Endpoint)).all()
    return [endpoint_response(item, db) for item in endpoints]


@router.get("/{endpoint_id}")
def get_endpoint(endpoint_id: str, db: Session = Depends(get_db)):
    endpoint = db.get(Endpoint, endpoint_id)
    if endpoint is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Endpoint not found")
    return endpoint_response(endpoint, db)


@router.patch("/{endpoint_id}")
def update_endpoint(endpoint_id: str, payload: dict, db: Session = Depends(get_db)):
    endpoint = db.get(Endpoint, endpoint_id)
    if endpoint is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Endpoint not found")
    for field in (
        "name",
        "url",
        "max_attempts",
        "initial_retry_delay",
        "max_retry_delay",
        "timeout_seconds",
        "max_concurrent_deliveries",
        "rate_limit_per_second",
    ):
        if field in payload:
            setattr(endpoint, field, payload[field])
    if "event_types" in payload:
        db.query(EndpointSubscription).filter(
            EndpointSubscription.endpoint_id == endpoint_id
        ).delete()
        db.flush()
        for event_type in payload["event_types"]:
            db.add(EndpointSubscription(endpoint_id=endpoint_id, event_type=event_type))
    db.commit()
    db.refresh(endpoint)
    return endpoint_response(endpoint, db)


@router.post("/{endpoint_id}/pause")
def pause_endpoint(endpoint_id: str, db: Session = Depends(get_db)):
    endpoint = db.get(Endpoint, endpoint_id)
    if endpoint is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Endpoint not found")
    endpoint.status = "PAUSED"
    db.commit()
    return endpoint_response(endpoint, db)


@router.post("/{endpoint_id}/resume")
def resume_endpoint(endpoint_id: str, db: Session = Depends(get_db)):
    endpoint = db.get(Endpoint, endpoint_id)
    if endpoint is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Endpoint not found")
    endpoint.status = "ACTIVE"
    db.commit()
    return endpoint_response(endpoint, db)


@router.post("/{endpoint_id}/rotate-secret")
def rotate_secret(endpoint_id: str, db: Session = Depends(get_db)):
    endpoint = db.get(Endpoint, endpoint_id)
    if endpoint is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Endpoint not found")
    secret = generate_endpoint_secret()
    endpoint.encrypted_secret = encrypt_secret(secret)
    db.commit()
    return endpoint_response(endpoint, db, secret)


@router.delete("/{endpoint_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_endpoint(endpoint_id: str, db: Session = Depends(get_db)):
    endpoint = db.get(Endpoint, endpoint_id)
    if endpoint is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Endpoint not found")
    endpoint.status = "ARCHIVED"
    db.commit()


def endpoint_response(endpoint: Endpoint, db: Session, secret: str | None = None) -> dict:
    event_types = db.scalars(
        select(EndpointSubscription.event_type).where(
            EndpointSubscription.endpoint_id == endpoint.id
        )
    ).all()
    result = {
        "id": endpoint.id,
        "name": endpoint.name,
        "url": endpoint.url,
        "event_types": event_types,
        "status": endpoint.status,
        "circuit_state": endpoint.circuit_state,
        "failure_streak": endpoint.failure_streak,
        "max_attempts": endpoint.max_attempts,
        "initial_retry_delay": endpoint.initial_retry_delay,
        "max_retry_delay": endpoint.max_retry_delay,
        "timeout_seconds": endpoint.timeout_seconds,
        "max_concurrent_deliveries": endpoint.max_concurrent_deliveries,
        "created_at": endpoint.created_at.isoformat(),
    }
    if secret is not None:
        result["signing_secret"] = secret
    return result
