from fastapi import FastAPI, Request, Response

from simulator.scenarios import handle_request
from simulator.state import state

app = FastAPI(title="DispatchLab Failure Simulator")


@app.post("/webhooks")
@app.post("/webhooks/{path:path}")
async def webhook(request: Request, path: str = "") -> Response:
    return await handle_request(request)


@app.post("/control")
def control(payload: dict) -> dict:
    with state.lock:
        if "scenario" in payload:
            state.scenario = payload["scenario"]
        if "fail_count" in payload:
            state.fail_count = int(payload["fail_count"])
        if "delay_seconds" in payload:
            state.delay_seconds = float(payload["delay_seconds"])
    return status()


@app.post("/reset")
def reset() -> dict:
    with state.lock:
        state.received_count = 0
        state.failure_index = 0
        state.history = []
    return status()


@app.get("/status")
def status() -> dict:
    with state.lock:
        return {
            "scenario": state.scenario,
            "fail_count": state.fail_count,
            "delay_seconds": state.delay_seconds,
            "received_count": state.received_count,
            "history": list(state.history or []),
        }
