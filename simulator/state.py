import threading
from dataclasses import dataclass


@dataclass
class SimulatorState:
    scenario: str = "always_success"
    fail_count: int = 0
    delay_seconds: float = 0.0
    received_count: int = 0
    history: list[dict] | None = None

    def __post_init__(self) -> None:
        self.history = []
        self.lock = threading.Lock()
        self.failure_index = 0


state = SimulatorState()
