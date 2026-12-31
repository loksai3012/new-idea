import os

import httpx


class DispatchLabClient:
    def __init__(self, base_url: str | None = None, api_key: str | None = None):
        self.base_url = (base_url or os.getenv("DISPATCHLAB_API_URL", "http://api:8000")).rstrip(
            "/"
        )
        self.api_key = api_key or os.getenv("DISPATCHLAB_API_KEY", "change-me-local-api-key")

    def request(self, method: str, path: str, **kwargs) -> httpx.Response:
        with httpx.Client(
            timeout=10,
            trust_env=False,
            headers={"Authorization": f"Bearer {self.api_key}"},
        ) as client:
            return client.request(method, self.base_url + path, **kwargs)

    def get_json(self, path: str) -> dict | list:
        response = self.request("GET", path)
        response.raise_for_status()
        return response.json()

    def post_json(self, path: str, payload: dict | None = None) -> dict:
        response = self.request("POST", path, json=payload or {})
        response.raise_for_status()
        return response.json()
