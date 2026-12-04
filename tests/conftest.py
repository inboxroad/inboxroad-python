from __future__ import annotations

import json
from typing import Any, Callable, Dict, List, Optional, Tuple

import httpx
import pytest

from inboxroad import Inboxroad

Handler = Callable[[httpx.Request], Tuple[int, Dict[str, str], Any]]


def make_client(handler: Handler) -> Inboxroad:
    """Build an SDK client backed by a MockTransport with the given handler."""
    client = Inboxroad("test-api-key", max_retries=0)
    original = client._http._client
    client._http._client = httpx.Client(
        base_url=original.base_url,
        timeout=original.timeout,
        headers=dict(original.headers),
        transport=httpx.MockTransport(_wrap(handler)),
    )
    original.close()
    return client


def _wrap(handler: Handler) -> Callable[[httpx.Request], httpx.Response]:
    def _inner(request: httpx.Request) -> httpx.Response:
        status, headers, body = handler(request)
        content = json.dumps(body).encode() if body is not None else b""
        return httpx.Response(status, headers=headers, content=content)

    return _inner


@pytest.fixture
def client_factory():
    return make_client


@pytest.fixture
def recorded() -> List[httpx.Request]:
    return []


@pytest.fixture
def ok_client(client_factory, recorded):
    """Client whose transport records requests and returns simple payloads."""

    def handler(request: httpx.Request) -> Tuple[int, Dict[str, str], Any]:
        recorded.append(request)
        return 200, {"X-RateLimit-Limit": "60", "X-RateLimit-Remaining": "59"}, {"ok": True}

    return client_factory(handler)


def json_body(request: httpx.Request) -> Optional[Any]:
    if not request.content:
        return None
    return json.loads(request.content)
