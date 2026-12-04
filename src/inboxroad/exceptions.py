"""Exception hierarchy for the Inboxroad SDK.

Every error raised by the SDK derives from :class:`InboxroadError`, so callers
can catch a single type. HTTP status codes map to subclasses:

- 400/422 -> :class:`ValidationError`
- 401     -> :class:`AuthenticationError`
- 403     -> :class:`PermissionError`
- 404     -> :class:`NotFoundError`
- 429     -> :class:`RateLimitError`
- 5xx     -> :class:`ServerError`
"""

from __future__ import annotations

from typing import Any, Dict, Optional

__all__ = [
    "InboxroadError",
    "APIConnectionError",
    "AuthenticationError",
    "PermissionError",
    "NotFoundError",
    "ValidationError",
    "RateLimitError",
    "ServerError",
]


class InboxroadError(Exception):
    """Base class for all errors raised by the Inboxroad SDK."""

    def __init__(self, message: str) -> None:
        super().__init__(message)
        self.message = message


class APIConnectionError(InboxroadError):
    """A network-level failure: timeout, DNS, or connection reset."""


class _APIStatusError(InboxroadError):
    """Base for errors tied to a specific HTTP response."""

    def __init__(
        self,
        message: str,
        *,
        status_code: int,
        body: Any = None,
        headers: Optional[Dict[str, str]] = None,
    ) -> None:
        super().__init__(message)
        self.status_code = status_code
        self.body = body
        self.headers = headers or {}


class AuthenticationError(_APIStatusError):
    """401: the API token is missing, invalid, or malformed."""


class PermissionError(_APIStatusError):
    """403: the token is valid but not allowed to perform this action.

    Note: shadows the built-in ``PermissionError`` inside this module; import
    the built-in explicitly if you need both.
    """


class NotFoundError(_APIStatusError):
    """404: the requested resource does not exist."""


class ValidationError(_APIStatusError):
    """400 or 422: the request failed validation.

    The v2 API returns a mapping of field name to list of messages, e.g.::

        {"page": ["Input should be a valid integer"], "non_field_errors": ["..."]}

    That mapping is available as :attr:`field_errors`.
    """

    def __init__(
        self,
        message: str,
        *,
        status_code: int,
        body: Any = None,
        headers: Optional[Dict[str, str]] = None,
    ) -> None:
        super().__init__(message, status_code=status_code, body=body, headers=headers)
        self.field_errors: Dict[str, Any] = {}
        if isinstance(body, dict):
            self.field_errors = body


class RateLimitError(_APIStatusError):
    """429: the per-key rate limit (60 requests/minute) was exceeded.

    :attr:`retry_after` is the number of seconds to wait, taken from the
    ``Retry-After`` response header. The built-in client already retries
    automatically with that delay; this error surfaces when retries are
    exhausted or disabled.
    """

    def __init__(
        self,
        message: str,
        *,
        status_code: int,
        body: Any = None,
        headers: Optional[Dict[str, str]] = None,
        retry_after: Optional[float] = None,
    ) -> None:
        super().__init__(message, status_code=status_code, body=body, headers=headers)
        self.retry_after = retry_after


class ServerError(_APIStatusError):
    """5xx: something failed on Inboxroad's side; safe to retry."""
