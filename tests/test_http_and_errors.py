from __future__ import annotations

from typing import Any, Dict, Tuple

import httpx
import pytest

from inboxroad import Inboxroad
from inboxroad.exceptions import (
    APIConnectionError,
    AuthenticationError,
    NotFoundError,
    PermissionError,
    RateLimitError,
    ServerError,
    ValidationError,
)
from inboxroad._http import RateLimit


def test_401_maps_to_authentication_error(client_factory) -> None:
    def handler(request: httpx.Request) -> Tuple[int, Dict[str, str], Any]:
        return 401, {}, {"detail": "Invalid token."}

    client = client_factory(handler)
    with pytest.raises(AuthenticationError) as exc:
        client.bounces.list()
    assert exc.value.status_code == 401


def test_403_maps_to_permission_error(client_factory) -> None:
    def handler(request: httpx.Request) -> Tuple[int, Dict[str, str], Any]:
        return 403, {}, {"detail": "not available for your account"}

    client = client_factory(handler)
    with pytest.raises(PermissionError):
        client.contacts.create("bp-1", "a@example.com")


def test_404_maps_to_not_found_error(client_factory) -> None:
    def handler(request: httpx.Request) -> Tuple[int, Dict[str, str], Any]:
        return 404, {}, {"detail": "No Route Match"}

    client = client_factory(handler)
    with pytest.raises(NotFoundError):
        client.contacts_lists.get("0000")


def test_422_maps_to_validation_error_with_fields(client_factory) -> None:
    def handler(request: httpx.Request) -> Tuple[int, Dict[str, str], Any]:
        return 422, {}, {"page": ["Input should be a valid integer"], "non_field_errors": ["bad"]}

    client = client_factory(handler)
    with pytest.raises(ValidationError) as exc:
        client.bounces.list(page="x")
    assert exc.value.field_errors["page"] == ["Input should be a valid integer"]


def test_429_maps_to_rate_limit_error_with_retry_after(client_factory) -> None:
    def handler(request: httpx.Request) -> Tuple[int, Dict[str, str], Any]:
        return 429, {"Retry-After": "23", "X-RateLimit-Remaining": "0"}, {"errors": ["Too many requests."]}

    client = client_factory(handler)
    with pytest.raises(RateLimitError) as exc:
        client.bounces.list()
    assert exc.value.retry_after == 23.0
    assert client.rate_limit is not None
    assert client.rate_limit.remaining == 0


def test_5xx_maps_to_server_error(client_factory) -> None:
    def handler(request: httpx.Request) -> Tuple[int, Dict[str, str], Any]:
        return 500, {}, "boom"

    client = client_factory(handler)
    with pytest.raises(ServerError):
        client.bounces.list()


def test_rate_limit_headers_exposed(client_factory, recorded) -> None:
    def handler(request: httpx.Request) -> Tuple[int, Dict[str, str], Any]:
        recorded.append(request)
        return 200, {"X-RateLimit-Limit": "60", "X-RateLimit-Remaining": "42", "X-RateLimit-Reset": "17"}, {}

    client = client_factory(handler)
    client.bounces.list()
    assert client.rate_limit == RateLimit(limit=60, remaining=42, reset_seconds=17.0)


def test_no_retry_when_max_retries_zero(client_factory) -> None:
    calls = {"n": 0}

    def handler(request: httpx.Request) -> Tuple[int, Dict[str, str], Any]:
        calls["n"] += 1
        return 500, {}, {}

    client = client_factory(handler)
    with pytest.raises(ServerError):
        client.bounces.list()
    assert calls["n"] == 1


def test_connection_error_maps_to_api_connection_error() -> None:
    def raise_timeout(request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectTimeout("timed out")

    transport = httpx.MockTransport(raise_timeout)
    client = Inboxroad("k")
    client._http._client = httpx.Client(base_url="https://webapi.inboxroad.com", transport=transport)
    with pytest.raises(APIConnectionError):
        client.bounces.list()
