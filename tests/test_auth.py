from __future__ import annotations

from typing import Any, Dict, Tuple

import httpx
import pytest

from inboxroad import AUTH_STYLE_BASIC, AUTH_STYLE_X_API_KEY, Inboxroad
from inboxroad._http import _auth_headers


def test_default_auth_uses_x_api_key(client_factory, recorded) -> None:
    def handler(request: httpx.Request) -> Tuple[int, Dict[str, str], Any]:
        recorded.append(request)
        return 200, {}, {}

    client = client_factory(handler)
    client.bounces.list()

    request = recorded[0]
    assert request.headers["X-API-Key"] == "test-api-key"
    assert "Authorization" not in request.headers


def test_basic_auth_style_sends_authorization_header() -> None:
    client = Inboxroad("test-api-key", auth_style=AUTH_STYLE_BASIC, max_retries=0)
    headers = client._http._client.headers
    assert headers["Authorization"] == "Basic test-api-key"
    assert "X-API-Key" not in headers
    client.close()


def test_auth_style_validation() -> None:
    with pytest.raises(ValueError):
        Inboxroad("k", auth_style="bearer")
    with pytest.raises(ValueError):
        Inboxroad("k", auth_style="")


def test_auth_headers_helper() -> None:
    assert _auth_headers("t", AUTH_STYLE_X_API_KEY) == {"X-API-Key": "t"}
    assert _auth_headers("t", AUTH_STYLE_BASIC) == {"Authorization": "Basic t"}
