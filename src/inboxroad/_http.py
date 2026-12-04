"""Low-level HTTP layer used by all resource clients.

Features:

- ``X-API-Key`` authentication by default (works across both the v1 and v2 APIs);
  the non-standard ``Authorization: Basic <token>`` format is available via
  ``auth_style="basic"``.
- Automatic retry with exponential backoff on connection errors and 5xx.
- Automatic retry on 429 honoring the ``Retry-After`` header.
- Rate-limit exposure via :attr:`HTTPClient.rate_limit` from the
  ``X-RateLimit-*`` headers.
- Typed exception mapping (see :mod:`inboxroad.exceptions`).
"""

from __future__ import annotations

import time
from dataclasses import dataclass
from typing import Any, Dict, Mapping, Optional

import httpx

from .exceptions import (
    APIConnectionError,
    AuthenticationError,
    NotFoundError,
    PermissionError,
    RateLimitError,
    ServerError,
    ValidationError,
    _APIStatusError,
)

__all__ = ["RateLimit", "HTTPClient"]

DEFAULT_BASE_URL = "https://webapi.inboxroad.com"
DEFAULT_TIMEOUT = 30.0
DEFAULT_MAX_RETRIES = 2
RETRY_STATUS_CODES = frozenset({429, 500, 502, 503, 504})

AUTH_STYLE_X_API_KEY = "x-api-key"
AUTH_STYLE_BASIC = "basic"
AUTH_STYLES = (AUTH_STYLE_X_API_KEY, AUTH_STYLE_BASIC)


def _auth_headers(api_key: str, auth_style: str) -> Dict[str, str]:
    if auth_style == AUTH_STYLE_BASIC:
        return {"Authorization": f"Basic {api_key}"}
    return {"X-API-Key": api_key}


@dataclass(frozen=True)
class RateLimit:
    """Snapshot of the per-key rate-limit headers from the last response."""

    limit: Optional[int]
    remaining: Optional[int]
    reset_seconds: Optional[float]

    @classmethod
    def from_headers(cls, headers: Mapping[str, str]) -> "RateLimit":
        def _int(name: str) -> Optional[int]:
            raw = headers.get(name)
            try:
                return int(raw) if raw is not None else None
            except (TypeError, ValueError):
                return None

        return cls(
            limit=_int("X-RateLimit-Limit"),
            remaining=_int("X-RateLimit-Remaining"),
            reset_seconds=_float(headers.get("X-RateLimit-Reset")),
        )


def _float(raw: Optional[str]) -> Optional[float]:
    try:
        return float(raw) if raw is not None else None
    except (TypeError, ValueError):
        return None


class HTTPClient:
    """Thin wrapper around ``httpx.Client`` with retries and error mapping."""

    def __init__(
        self,
        api_key: str,
        *,
        base_url: str = DEFAULT_BASE_URL,
        timeout: float = DEFAULT_TIMEOUT,
        max_retries: int = DEFAULT_MAX_RETRIES,
        backoff_factor: float = 0.5,
        auth_style: str = AUTH_STYLE_X_API_KEY,
        client: Optional[httpx.Client] = None,
    ) -> None:
        if not api_key:
            raise ValueError("api_key must be a non-empty string")
        if auth_style not in AUTH_STYLES:
            raise ValueError(
                f"auth_style must be one of {AUTH_STYLES}, got {auth_style!r}"
            )
        self._backoff_factor = backoff_factor
        self._max_retries = max_retries
        self.rate_limit: Optional[RateLimit] = None
        self._client = client or httpx.Client(
            base_url=base_url,
            timeout=timeout,
            headers={
                **_auth_headers(api_key, auth_style),
                "Content-Type": "application/json",
                "Accept": "application/json",
                "User-Agent": "inboxroad-python/0.1.0",
            },
        )

    def close(self) -> None:
        self._client.close()

    def request(
        self,
        method: str,
        path: str,
        *,
        params: Optional[Mapping[str, Any]] = None,
        json: Any = None,
    ) -> Any:
        """Perform one request and return the parsed JSON body (or ``None``).

        Retries transient failures (connection errors, 5xx, 429) up to
        ``max_retries`` times, then maps the final response to a typed
        exception for any error status.
        """
        clean_params = {k: v for k, v in (params or {}).items() if v is not None}
        attempt = 0
        while True:
            try:
                response = self._client.request(
                    method, path, params=clean_params, json=json
                )
            except (httpx.TimeoutException, httpx.TransportError) as exc:
                if attempt >= self._max_retries:
                    raise APIConnectionError(str(exc)) from exc
                self._sleep_backoff(attempt)
                attempt += 1
                continue

            self.rate_limit = RateLimit.from_headers(response.headers)

            if response.status_code in RETRY_STATUS_CODES and (
                attempt < self._max_retries
            ):
                self._sleep_backoff(attempt, response)
                attempt += 1
                continue

            if response.status_code >= 400:
                raise self._error_for(response)

            if not response.content:
                return None
            return response.json()

    def _sleep_backoff(self, attempt: int, response: Optional[httpx.Response] = None) -> None:
        retry_after = _retry_after_seconds(response) if response is not None else None
        if retry_after is not None:
            time.sleep(min(retry_after, 60.0))
            return
        time.sleep(self._backoff_factor * (2**attempt))

    @staticmethod
    def _error_for(response: httpx.Response) -> _APIStatusError:
        status = response.status_code
        headers = dict(response.headers)
        try:
            body: Any = response.json()
        except ValueError:
            body = response.text

        message = _extract_message(status, body)

        if status == 401:
            return AuthenticationError(message, status_code=status, body=body, headers=headers)
        if status == 403:
            return PermissionError(message, status_code=status, body=body, headers=headers)
        if status == 404:
            return NotFoundError(message, status_code=status, body=body, headers=headers)
        if status in (400, 422):
            return ValidationError(message, status_code=status, body=body, headers=headers)
        if status == 429:
            return RateLimitError(
                message,
                status_code=status,
                body=body,
                headers=headers,
                retry_after=_retry_after_seconds(response),
            )
        return ServerError(message, status_code=status, body=body, headers=headers)


def _retry_after_seconds(response: httpx.Response) -> Optional[float]:
    raw = response.headers.get("Retry-After")
    try:
        return float(raw) if raw is not None else None
    except (TypeError, ValueError):
        return None


def _extract_message(status: int, body: Any) -> str:
    if isinstance(body, dict):
        errors = body.get("errors")
        if isinstance(errors, list) and errors:
            return f"HTTP {status}: {errors[0]}"
        for key in ("detail", "message"):
            if isinstance(body.get(key), str):
                return f"HTTP {status}: {body[key]}"
        if body:
            return f"HTTP {status}: {body}"
    elif isinstance(body, str) and body:
        return f"HTTP {status}: {body}"
    return f"HTTP {status}"
