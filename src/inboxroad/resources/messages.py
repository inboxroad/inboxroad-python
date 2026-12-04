"""v1 Sending API: POST /api/v1/messages."""

from __future__ import annotations

from typing import Any, Dict, Optional

from .._http import HTTPClient
from ..models import Attachment, Message

__all__ = ["MessagesResource"]


class MessagesResource:
    """Send transactional and marketing email through the v1 Sending API."""

    def __init__(self, http: HTTPClient) -> None:
        self._http = http

    def send(
        self,
        from_email: str,
        to_email: str,
        subject: str,
        *,
        from_name: Optional[str] = None,
        to_name: Optional[str] = None,
        reply_to_email: Optional[str] = None,
        reply_to_name: Optional[str] = None,
        text: Optional[str] = None,
        html: Optional[str] = None,
        headers: Optional[Dict[str, str]] = None,
        attachments: Optional[list[Attachment]] = None,
        **extra: Any,
    ) -> Dict[str, Any]:
        """Send a single message.

        Returns the API response, which contains a message id for tracking.
        ``extra`` catches any additional documented body fields.
        """
        message = Message(
            from_email=from_email,
            to_email=to_email,
            subject=subject,
            from_name=from_name,
            to_name=to_name,
            reply_to_email=reply_to_email,
            reply_to_name=reply_to_name,
            text=text,
            html=html,
            headers=headers,
            attachments=attachments,
        )
        payload = message.to_dict()
        payload.update(extra)
        return self._http.request("POST", "/api/v1/messages", json=payload)

    def send_message(self, message: Message) -> Dict[str, Any]:
        """Send a pre-built :class:`~inboxroad.models.Message`."""
        return self._http.request("POST", "/api/v1/messages", json=message.to_dict())
