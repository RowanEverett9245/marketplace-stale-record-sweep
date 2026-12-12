from __future__ import annotations

import os
import time
from types import SimpleNamespace
from typing import Any

import requests

BASE_URL = "https://api.infrai.cc"


class InfraiError(Exception):
    def __init__(self, code: str, error: dict[str, Any], status_code: int):
        self.code = code
        self.error = error
        self.status_code = status_code
        super().__init__(f"{code} (status={status_code})")


class InfraiTransportError(Exception):
    pass


def _key() -> str:
    return os.environ["INFRAI_API_KEY"]


def _headers(idempotency_key: str | None = None) -> dict[str, str]:
    headers = {
        "Authorization": f"Bearer {_key()}",
        "Content-Type": "application/json",
    }
    if idempotency_key:
        headers["Idempotency-Key"] = idempotency_key
    return headers


def _request(method: str, path: str, *, json: dict[str, Any] | None = None, idempotency_key: str | None = None) -> dict[str, Any]:
    url = f"{BASE_URL}{path}"
    delay = 1.0
    for attempt in range(5):
        response = requests.request(
            method=method,
            url=url,
            json=json,
            headers=_headers(idempotency_key=idempotency_key),
            timeout=30,
        )

        try:
            envelope = response.json()
        except ValueError as exc:
            if response.status_code == 429 and attempt < 4:
                retry_after = response.headers.get("Retry-After")
                sleep_for = float(retry_after) if retry_after else delay
                time.sleep(sleep_for)
                delay *= 2
                continue
            if response.status_code >= 500:
                raise InfraiTransportError(f"transport failure status={response.status_code}") from exc
            raise

        if response.status_code == 429 and attempt < 4:
            retry_after = response.headers.get("Retry-After")
            sleep_for = float(retry_after) if retry_after else delay
            time.sleep(sleep_for)
            delay *= 2
            continue

        if not envelope.get("ok"):
            error = envelope.get("error") or {}
            raise InfraiError(str(error.get("code", "unknown_error")), error, response.status_code)

        if response.status_code >= 500:
            raise InfraiTransportError(f"transport failure status={response.status_code}")

        return envelope.get("data") or {}

    raise InfraiTransportError("transport failure status=429")


cron = SimpleNamespace(
    create=lambda **kw: _request("POST", "/v1/cron/create", json=kw, idempotency_key=kw.get("task")),
)

queue = SimpleNamespace(
    create=lambda **kw: _request("POST", "/v1/queue/create", json=kw, idempotency_key=str(kw)),
    publish=lambda **kw: _request("POST", "/v1/queue/publish", json=kw, idempotency_key=str(kw.get("payload"))),
    consume=lambda **kw: _request("POST", "/v1/queue/consume", json=kw),
    ack=lambda **kw: _request("POST", "/v1/queue/ack", json=kw),
)
