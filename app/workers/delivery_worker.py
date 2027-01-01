import socket
import time
import uuid
from datetime import UTC, datetime, timedelta

import httpx
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.security import decrypt_secret
from app.database.database import SessionLocal
from app.models.delivery import Delivery, DeliveryAttempt
from app.models.endpoint import Endpoint
from app.models.event import Event
from app.services.circuit_breaker import is_open, record_failure, record_success
from app.services.retry_service import (
    calculate_retry_delay,
    classify_http_status,
    retry_after_seconds,
)
from app.services.signing_service import standard_headers
from app.services.url_security import validate_destination_url


class DeliveryWorker:
    def __init__(self, worker_id: str | None = None, transport: httpx.BaseTransport | None = None):
        self.worker_id = worker_id or f"worker-{uuid.uuid4()}"
        settings = get_settings()
        self.transport = transport
        self.lease_seconds = settings.lease_seconds
        self.timeout = settings.request_timeout
        self.poll_interval = settings.poll_interval
        self.running = True

    def claim_one(self, db: Session) -> tuple[Delivery, Event, Endpoint, DeliveryAttempt] | None:
        now = datetime.now(UTC)
        candidates = db.scalars(
            select(Delivery)
            .join(Endpoint, Endpoint.id == Delivery.endpoint_id)
            .where(
                Delivery.status.in_(("PENDING", "RETRY_SCHEDULED")),
                Delivery.available_at <= now,
                Endpoint.status == "ACTIVE",
            )
            .order_by(Delivery.available_at, Delivery.created_at)
            .with_for_update(skip_locked=True)
            .limit(25)
        ).all()
        for delivery in candidates:
            endpoint = db.get(Endpoint, delivery.endpoint_id)
            if endpoint is None:
                continue
            if is_open(endpoint, now):
                continue
            active_count = (
                db.scalar(
                    select(__import__("sqlalchemy").func.count(Delivery.id)).where(
                        Delivery.endpoint_id == endpoint.id,
                        Delivery.status == "PROCESSING",
                    )
                )
                or 0
            )
            if active_count >= endpoint.max_concurrent_deliveries:
                continue
            event = db.get(Event, delivery.event_id)
            if event is None:
                continue
            lease_token = str(uuid.uuid4())
            delivery.status = "PROCESSING"
            delivery.lease_owner = self.worker_id
            delivery.lease_token = lease_token
            delivery.lease_expires_at = now + timedelta(seconds=self.lease_seconds)
            delivery.attempt_count += 1
            attempt = DeliveryAttempt(
                delivery_id=delivery.id,
                attempt_number=delivery.attempt_count,
                worker_id=self.worker_id,
                started_at=now,
            )
            db.add(attempt)
            db.commit()
            db.refresh(delivery)
            db.refresh(attempt)
            return delivery, event, endpoint, attempt
        db.commit()
        return None

    def process_one(self) -> bool:
        with SessionLocal() as db:
            claimed = self.claim_one(db)
            if claimed is None:
                return False
        delivery, event, endpoint, attempt = claimed
        self.deliver(db_delivery_id=delivery.id, db_attempt_id=attempt.id)
        return True

    def deliver(self, db_delivery_id: str, db_attempt_id: str) -> None:
        with SessionLocal() as db:
            delivery = db.get(Delivery, db_delivery_id)
            attempt = db.get(DeliveryAttempt, db_attempt_id)
            event = db.get(Event, delivery.event_id)
            endpoint = db.get(Endpoint, delivery.endpoint_id)
            lease_token = delivery.lease_token
            if attempt is None or attempt.worker_id != self.worker_id:
                return
            try:
                validate_destination_url(endpoint.url)
                secret = decrypt_secret(endpoint.encrypted_secret)
                headers = standard_headers(event.id, bytes(event.payload_raw), secret)
            except Exception as exc:
                self._record_result(
                    db,
                    delivery,
                    attempt,
                    endpoint,
                    outcome="PERMANENT",
                    error_type="configuration_error",
                    error_message=str(exc),
                )
                return

            started = time.monotonic()
            try:
                client_kwargs = {
                    "timeout": endpoint.timeout_seconds,
                    "follow_redirects": False,
                    "trust_env": False,
                }
                if self.transport is not None:
                    client_kwargs["transport"] = self.transport
                with httpx.Client(**client_kwargs) as client:
                    response = client.post(
                        endpoint.url, content=bytes(event.payload_raw), headers=headers
                    )
                latency = int((time.monotonic() - started) * 1000)
                outcome = classify_http_status(response.status_code)
                retry_after = retry_after_seconds(response.headers.get("Retry-After"))
                excerpt = response.text[:1024]
                if outcome == "SUCCEEDED":
                    self._record_result(
                        db,
                        delivery,
                        attempt,
                        endpoint,
                        outcome="SUCCEEDED",
                        http_status=response.status_code,
                        latency_ms=latency,
                        response_excerpt=excerpt,
                        lease_token=lease_token,
                    )
                elif outcome == "RETRY":
                    self._record_result(
                        db,
                        delivery,
                        attempt,
                        endpoint,
                        outcome="RETRY",
                        http_status=response.status_code,
                        latency_ms=latency,
                        response_excerpt=excerpt,
                        retry_after=retry_after,
                        lease_token=lease_token,
                    )
                else:
                    self._record_result(
                        db,
                        delivery,
                        attempt,
                        endpoint,
                        outcome="PERMANENT",
                        http_status=response.status_code,
                        latency_ms=latency,
                        response_excerpt=excerpt,
                        lease_token=lease_token,
                    )
            except httpx.TimeoutException as exc:
                latency = int((time.monotonic() - started) * 1000)
                self._record_result(
                    db,
                    delivery,
                    attempt,
                    endpoint,
                    outcome="RETRY",
                    error_type="timeout",
                    error_message=str(exc),
                    latency_ms=latency,
                    lease_token=lease_token,
                )
            except (httpx.RequestError, socket.gaierror, OSError) as exc:
                latency = int((time.monotonic() - started) * 1000)
                self._record_result(
                    db,
                    delivery,
                    attempt,
                    endpoint,
                    outcome="RETRY",
                    error_type="connection_error",
                    error_message=str(exc),
                    latency_ms=latency,
                    lease_token=lease_token,
                )

    def _record_result(
        self,
        db: Session,
        delivery: Delivery,
        attempt: DeliveryAttempt,
        endpoint: Endpoint,
        *,
        outcome: str,
        http_status: int | None = None,
        latency_ms: int | None = None,
        response_excerpt: str | None = None,
        error_type: str | None = None,
        error_message: str | None = None,
        retry_after: float | None = None,
        lease_token: str | None = None,
    ) -> None:
        now = datetime.now(UTC)
        if lease_token is not None and delivery.lease_token != lease_token:
            return
        attempt.completed_at = now
        attempt.latency_ms = latency_ms
        attempt.http_status_code = http_status
        attempt.outcome = outcome
        attempt.error_type = error_type
        attempt.error_message = error_message
        attempt.response_excerpt = response_excerpt[:1024] if response_excerpt else None

        if outcome == "SUCCEEDED":
            delivery.status = "SUCCEEDED"
            delivery.completed_at = now
            delivery.last_error = None
            delivery.lease_token = None
            delivery.lease_owner = None
            delivery.lease_expires_at = None
            record_success(db, endpoint)
            db.commit()
            return

        retryable = outcome == "RETRY"
        if retryable or outcome == "PERMANENT":
            if outcome == "PERMANENT":
                retryable = False
            if retryable:
                record_failure(db, endpoint)
            else:
                endpoint.failure_streak = 0
            if delivery.attempt_count >= endpoint.max_attempts or not retryable:
                delivery.status = "DEAD_LETTER"
                delivery.completed_at = now
                delivery.last_error = error_message or f"HTTP {http_status}"
            else:
                delay = retry_after
                if delay is None:
                    delay = calculate_retry_delay(
                        delivery.attempt_count,
                        endpoint.initial_retry_delay,
                        endpoint.max_retry_delay,
                    )
                retry_time = now + timedelta(seconds=delay)
                attempt.next_retry_at = retry_time
                delivery.status = "RETRY_SCHEDULED"
                delivery.available_at = retry_time
                delivery.last_error = error_message or f"HTTP {http_status}"
        delivery.lease_token = None
        delivery.lease_owner = None
        delivery.lease_expires_at = None
        db.commit()

    def run(self) -> None:
        while self.running:
            try:
                self.process_one()
            except Exception:
                time.sleep(self.poll_interval)
            time.sleep(self.poll_interval)

    def stop(self) -> None:
        self.running = False
