"""v1 Sending API: GET /api/v1/bounces."""

from __future__ import annotations

from typing import Any, Dict, Iterator, List, Optional

from .._http import HTTPClient
from .._pagination import Page, paginate
from ..models import Bounce

__all__ = ["BouncesResource"]

PATH = "/api/v1/bounces"


class BouncesResource:
    """Retrieve bounce events to keep your sender reputation healthy.

    By default the API returns only hard bounces; pass ``include_soft=True``
    to also receive soft and expired bounces.
    """

    def __init__(self, http: HTTPClient) -> None:
        self._http = http

    def list(
        self,
        *,
        last_id: Optional[str] = None,
        order: Optional[str] = None,
        include_soft: Optional[bool] = None,
        page: Optional[int] = None,
        page_size: Optional[int] = None,
    ) -> Page:
        """Fetch one page of bounce events."""
        params = self._params(
            last_id=last_id,
            order=order,
            include_soft=include_soft,
            page=page,
            page_size=page_size,
        )
        return Page.from_payload(self._http.request("GET", PATH, params=params))

    def iter(
        self,
        *,
        last_id: Optional[str] = None,
        order: Optional[str] = None,
        include_soft: Optional[bool] = None,
        page_size: Optional[int] = None,
    ) -> Iterator[Bounce]:
        """Iterate over all matching bounce events, following pagination."""
        params = self._params(
            last_id=last_id,
            order=order,
            include_soft=include_soft,
            page_size=page_size,
        )
        pages = paginate(lambda p: Page.from_payload(self._http.request("GET", PATH, params=p)), params)
        for item in pages:
            yield Bounce.from_dict(item)

    def list_records(self, **kwargs: Any) -> List[Bounce]:
        """Collect every matching bounce event into a list of models.

        Prefer :meth:`iter` for large result sets; this materializes all pages.
        """
        return list(self.iter(**kwargs))

    @staticmethod
    def _params(
        *,
        last_id: Optional[str] = None,
        order: Optional[str] = None,
        include_soft: Optional[bool] = None,
        page: Optional[int] = None,
        page_size: Optional[int] = None,
    ) -> Dict[str, Any]:
        return {
            "last_id": last_id,
            "order": order,
            "include_soft": 1 if include_soft else None,
            "page": page,
            "page_size": page_size,
        }
