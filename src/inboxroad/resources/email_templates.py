"""v2 Contacts API: read-only email templates."""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from .._http import HTTPClient
from ..models import EmailTemplate

__all__ = ["EmailTemplatesResource"]

PATH = "/api/v2/email-templates/"

CATEGORIES = ("newsletters", "workflows", "transactional")
ORDER_BY_FIELDS = ("name", "categories", "template_type", "created_at", "updated_at")


class EmailTemplatesResource:
    """List email templates built in the Inboxroad template builder.

    The endpoint is read-only: templates cannot be created or edited through
    the API.
    """

    def __init__(self, http: HTTPClient) -> None:
        self._http = http

    def list(
        self,
        *,
        categories: Optional[List[str]] = None,
        order_by: Optional[str] = None,
        ordering: Optional[str] = None,
    ) -> List[EmailTemplate]:
        """List email templates.

        ``categories`` filters by one or more of :data:`CATEGORIES`;
        ``order_by`` is one of :data:`ORDER_BY_FIELDS` and ``ordering`` is
        ``asc`` or ``desc`` (default ``desc``). The endpoint is not paginated.
        """
        params: Dict[str, Any] = {"order_by": order_by, "ordering": ordering}
        if categories:
            params["categories"] = list(categories)
        payload = self._http.request("GET", PATH, params=params)
        items = payload if isinstance(payload, list) else (payload.get("results") or [])
        return [EmailTemplate.from_dict(item) for item in items]

    def usage(self, template_id: str) -> Dict[str, Any]:
        """Return the campaigns and contact lists that use a template.

        Useful before editing or deleting a template in the dashboard.
        """
        return self._http.request("GET", f"{PATH}{template_id}/usage/")
