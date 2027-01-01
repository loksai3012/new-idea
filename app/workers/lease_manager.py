import time

from app.database.database import SessionLocal
from app.services.recovery_service import recover_expired_leases


def lease_recovery_loop(poll_interval: float = 5.0) -> None:
    running = True
    while running:
        with SessionLocal() as db:
            recover_expired_leases(db)
        time.sleep(poll_interval)
