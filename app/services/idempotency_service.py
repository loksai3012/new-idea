from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.event import IdempotencyRecord


def find_idempotent(db: Session, workspace_id: str, key: str) -> IdempotencyRecord | None:
    return db.scalar(
        select(IdempotencyRecord).where(
            IdempotencyRecord.workspace_id == workspace_id,
            IdempotencyRecord.idempotency_key == key,
        )
    )
