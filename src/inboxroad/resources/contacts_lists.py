"""v2 Contacts API: /api/v2/contacts-lists."""

from __future__ import annotations

from typing import Any, Dict, Iterator, Optional

from .._http import HTTPClient
from .._pagination import Page, paginate
from ..models import ContactList

__all__ = ["ContactsListsResource"]

PATH = "/api/v2/contacts-lists/"

ALLOWED_COLORS = (
    "#cc9ccb", "#f0f080", "#ecd12d", "#dadabc", "#7cb7de", "#b6d8d5",
    "#065358", "#dbe3b4", "#c1cceb", "#944c6d", "#f7819b", "#f9c8cb",
)
"""The palette values the API accepts for ``color``."""


class ContactsListsResource:
    """Manage contact lists (blueprints) in the v2 Contacts API."""

    def __init__(self, http: HTTPClient) -> None:
        self._http = http

    def list(
        self,
        *,
        page: Optional[int] = None,
        page_size: Optional[int] = None,
    ) -> Page:
        """Fetch one page of contact lists."""
        params: Dict[str, Any] = {"page": page, "page_size": page_size}
        return Page.from_payload(self._http.request("GET", PATH, params=params))

    def iter(
        self,
        *,
        page_size: Optional[int] = None,
    ) -> Iterator[ContactList]:
        """Iterate over all contact lists, following pagination when present."""
        params: Dict[str, Any] = {"page_size": page_size}
        pages = paginate(lambda p: Page.from_payload(self._http.request("GET", PATH, params=p)), params)
        for item in pages:
            yield ContactList.from_dict(item)

    def get(self, blueprint_id: str) -> ContactList:
        """Fetch one contact list, including its ``sorted_fields`` schema."""
        data = self._http.request("GET", f"{PATH}{blueprint_id}/")
        return ContactList.from_dict(data)

    def create(
        self,
        *,
        label: str,
        color: str,
        description: Optional[str] = None,
        unsub_success_redirect_url: Optional[str] = None,
        unsub_failed_redirect_url: Optional[str] = None,
        welcome_on_embed_form_subscribe: Optional[bool] = None,
        welcome_on_single_contact_add: Optional[bool] = None,
        welcome_email_subject: Optional[str] = None,
        welcome_email_template_id: Optional[str] = None,
        welcome_sender_profile_id: Optional[str] = None,
        double_opt_in: Optional[Dict[str, Any]] = None,
    ) -> ContactList:
        """Create a contact list.

        ``color`` must be one of :data:`ALLOWED_COLORS`. Pass
        ``double_opt_in`` as a dict with the documented keys (``enabled``,
        ``email_subject``, ``sender_profile_id``, ``email_template_id`` and
        optionally ``pending_days``, ``confirmation_redirect_url``).
        """
        payload: Dict[str, Any] = {"label": label, "color": color}
        optional = {
            "description": description,
            "unsub_success_redirect_url": unsub_success_redirect_url,
            "unsub_failed_redirect_url": unsub_failed_redirect_url,
            "welcome_on_embed_form_subscribe": welcome_on_embed_form_subscribe,
            "welcome_on_single_contact_add": welcome_on_single_contact_add,
            "welcome_email_subject": welcome_email_subject,
            "welcome_email_template_id": welcome_email_template_id,
            "welcome_sender_profile_id": welcome_sender_profile_id,
        }
        payload.update({k: v for k, v in optional.items() if v is not None})
        if double_opt_in is not None:
            payload["double_opt_in"] = double_opt_in
        data = self._http.request("POST", PATH, json=payload)
        return ContactList.from_dict(data)
