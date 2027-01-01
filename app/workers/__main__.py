import threading

from app.database.database import Base, engine
from app.workers.lease_manager import lease_recovery_loop
from app.workers.worker_pool import WorkerPool

if __name__ == "__main__":
    Base.metadata.create_all(bind=engine)
    recovery_thread = threading.Thread(target=lease_recovery_loop, daemon=True)
    recovery_thread.start()
    pool = WorkerPool()
    pool.start()
    try:
        while True:
            import time

            time.sleep(1)
    except KeyboardInterrupt:
        pool.stop()
