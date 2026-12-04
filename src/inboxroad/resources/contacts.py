"""v2 Contacts API: contacts inside a contacts list."""

from __future__ import annotations

from typing import Any, Dict, Optional

from .._http import HTTPClient
from ..models import Contact

__all__ = ["ContactsResource"]


class ContactsResource:
    """Create and manage contacts inside a contacts list."""

    def __init__(self, http: HTTPClient) -> None:
        self._http = http

    def create(
        self,
        blueprint_id: str,
        email: str,
        *,
        first_name: Optional[str] = None,
        last_name: Optional[str] = None,
        status: Optional[str] = None,
        **custom_fields: Any,
    ) -> Contact:
        """Add one contact to a contacts list.

        ``status`` accepts ``subscribed`` (default) or ``unsubscribed``.
        Any extra keyword arguments are sent as custom fields and are
        validated by the API against the list's field schema.
        """
        payload: Dict[str, Any] = {"email": email}
        for key, value in (
            ("first_name", first_name),
            ("last_name", last_name),
            ("status", status),
        ):
            if value is not None:
                payload[key] = value
        payload.update(custom_fields)
        data = self._http.request(
            "POST", f"/api/v2/contacts-lists/{blueprint_id}/contacts/", json=payload
        )
        return Contact.from_dict(data)
