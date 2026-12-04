"""Inboxroad Python SDK.

Official-style client for the Inboxroad Web API:

- v1 Sending API: send email, retrieve bounces and complaints.
- v2 Contacts API: manage contact lists, contacts, and read email templates.

Basic usage::

    from inboxroad import Inboxroad

    client = Inboxroad(api_key="your-api-token")
    client.messages.send(
        from_email="sender@example.com",
        from_name="Example Sender",
        to_email="recipient@example.com",
        subject="Hello from Inboxroad",
        text="Plain-text body",
        html="<h1>HTML body</h1>",
    )

Both API versions use the same token, sent via the ``X-API-Key`` header.
"""

from __future__ import annotations

from typing import Optional

from ._http import (
    AUTH_STYLES,
    AUTH_STYLE_BASIC,
    AUTH_STYLE_X_API_KEY,
    DEFAULT_BASE_URL,
    DEFAULT_MAX_RETRIES,
    DEFAULT_TIMEOUT,
    HTTPClient,
    RateLimit,
)
from .resources import (
    ContactsListsResource,
    ContactsResource,
    EmailTemplatesResource,
    MessagesResource,
)
from .resources.bounces import BouncesResource
from .resources.complaints import ComplaintsResource

__version__ = "0.1.0"

__all__ = [
    "Inboxroad",
    "RateLimit",
    "AUTH_STYLES",
    "AUTH_STYLE_BASIC",
    "AUTH_STYLE_X_API_KEY",
    "__version__",
]


class Inboxroad:
    """Entry point for the Inboxroad Web API.

    Attributes:
        messages: v1 sending (POST /api/v1/messages).
        bounces: v1 bounce events.
        complaints: v1 complaint (feedback-loop) events.
        contacts_lists: v2 contact list management.
        contacts: v2 contacts inside a list.
        email_templates: v2 read-only email templates.
    """

    def __init__(
        self,
        api_key: str,
        *,
        base_url: str = DEFAULT_BASE_URL,
        timeout: float = DEFAULT_TIMEOUT,
        max_retries: int = DEFAULT_MAX_RETRIES,
        backoff_factor: float = 0.5,
        auth_style: str = AUTH_STYLE_X_API_KEY,
    ) -> None:
        """Create a client.

        ``auth_style`` selects the authentication header: ``"x-api-key"``
        (default, recommended) sends ``X-API-Key: <token>``; ``"basic"``
        sends the non-standard ``Authorization: Basic <token>`` format that
        older integrations may rely on.
        """
        self._http = HTTPClient(
            api_key,
            base_url=base_url,
            timeout=timeout,
            max_retries=max_retries,
            backoff_factor=backoff_factor,
            auth_style=auth_style,
        )
        self.messages = MessagesResource(self._http)
        self.bounces = BouncesResource(self._http)
        self.complaints = ComplaintsResource(self._http)
        self.contacts_lists = ContactsListsResource(self._http)
        self.contacts = ContactsResource(self._http)
        self.email_templates = EmailTemplatesResource(self._http)

    @property
    def rate_limit(self) -> Optional[RateLimit]:
        """Rate-limit snapshot from the most recent response, if any."""
        return self._http.rate_limit

    def close(self) -> None:
        """Close the underlying HTTP connection pool."""
        self._http.close()

    def __enter__(self) -> "Inboxroad":
        return self

    def __exit__(self, *exc_info: object) -> None:
        self.close()
