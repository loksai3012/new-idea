import time

from fastapi import Request, Response

from simulator.state import state


async def handle_request(request: Request) -> Response:
    body = await request.body()
    with state.lock:
        state.received_count += 1
        request_number = state.received_count
        state.history.append(
            {
                "request_number": request_number,
                "webhook_id": request.headers.get("webhook-id"),
                "timestamp": request.headers.get("webhook-timestamp"),
                "body_bytes": len(body),
            }
        )
        scenario = state.scenario
        fail_count = state.fail_count
        delay = state.delay_seconds

    if delay:
        time.sleep(delay)

    if scenario == "fail_first_n" and request_number <= fail_count:
        return Response(status_code=500, content="simulated failure")
    if scenario == "always_fail":
        return Response(status_code=500, content="always failing")
    if scenario == "rate_limit":
        return Response(
            status_code=429,
            content="rate limited",
            headers={"Retry-After": "1"},
        )
    if scenario == "timeout":
        time.sleep(max(delay, 15.0))
        return Response(status_code=200, content="late success")
    if scenario == "invalid_request":
        return Response(status_code=400, content="invalid request")
    if scenario == "unavailable":
        return Response(status_code=503, content="unavailable")
    return Response(status_code=200, content="received")
