import threading

from app.core.config import get_settings
from app.workers.delivery_worker import DeliveryWorker


class WorkerPool:
    def __init__(self, size: int | None = None):
        self.workers = [
            DeliveryWorker(worker_id=f"worker-{index}")
            for index in range(size or get_settings().worker_count)
        ]
        self.threads: list[threading.Thread] = []

    def start(self) -> None:
        for worker in self.workers:
            thread = threading.Thread(target=worker.run, name=worker.worker_id, daemon=True)
            thread.start()
            self.threads.append(thread)

    def stop(self) -> None:
        for worker in self.workers:
            worker.stop()
        for thread in self.threads:
            thread.join(timeout=get_settings().lease_seconds)
