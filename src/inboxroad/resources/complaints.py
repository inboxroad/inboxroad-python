"""v1 Sending API: GET /api/v1/fbl (feedback loop / complaints)."""

from __future__ import annotations

from typing import Any, Dict, Iterator, List, Optional

from .._http import HTTPClient
from .._pagination import Page, paginate
from ..models import Complaint

__all__ = ["ComplaintsResource"]

PATH = "/api/v1/fbl"


class ComplaintsResource:
    """Retrieve complaint (feedback-loop) events.

    A complaint happens when a recipient marks your email as spam; monitoring
    these protects your sender reputation.
    """

    def __init__(self, http: HTTPClient) -> None:
        self._http = http

    def list(
        self,
        *,
        last_id: Optional[str] = None,
        order: Optional[str] = None,
        page: Optional[int] = None,
        page_size: Optional[int] = None,
    ) -> Page:
        """Fetch one page of complaint events."""
        params = self._params(
            last_id=last_id, order=order, page=page, page_size=page_size
        )
        return Page.from_payload(self._http.request("GET", PATH, params=params))

    def iter(
        self,
        *,
        last_id: Optional[str] = None,
        order: Optional[str] = None,
        page_size: Optional[int] = None,
    ) -> Iterator[Complaint]:
        """Iterate over all matching complaint events, following pagination."""
        params = self._params(last_id=last_id, order=order, page_size=page_size)
        pages = paginate(lambda p: Page.from_payload(self._http.request("GET", PATH, params=p)), params)
        for item in pages:
            yield Complaint.from_dict(item)

    def list_records(self, **kwargs: Any) -> List[Complaint]:
        """Collect every matching complaint event into a list of models."""
        return list(self.iter(**kwargs))

    @staticmethod
    def _params(
        *,
        last_id: Optional[str] = None,
        order: Optional[str] = None,
        page: Optional[int] = None,
        page_size: Optional[int] = None,
    ) -> Dict[str, Any]:
        return {
            "last_id": last_id,
            "order": order,
            "page": page,
            "page_size": page_size,
        }
