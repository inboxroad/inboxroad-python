"""Pagination helpers for list endpoints.

The v1 Sending API (bounces, complaints) returns a Django REST Framework
style envelope::

    {"count": 123, "next": "…", "previous": "…", "results": [ … ]}

Some list endpoints return a plain array instead (for example the v2 email
templates list is not paginated). :func:`paginate` accepts both shapes.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Callable, Dict, Iterator, List, Optional

__all__ = ["Page", "paginate"]


@dataclass
class Page:
    """One page of results plus pagination metadata when available."""

    results: List[Dict[str, Any]]
    count: Optional[int] = None
    next_url: Optional[str] = None
    previous_url: Optional[str] = None

    @classmethod
    def from_payload(cls, payload: Any) -> "Page":
        if isinstance(payload, dict) and "results" in payload:
            return cls(
                results=payload.get("results") or [],
                count=payload.get("count"),
                next_url=payload.get("next"),
                previous_url=payload.get("previous"),
            )
        if isinstance(payload, list):
            return cls(results=payload)
        return cls(results=[payload])


def paginate(
    fetch_page: Callable[[Optional[Dict[str, Any]]], Page],
    params: Optional[Dict[str, Any]] = None,
) -> Iterator[Dict[str, Any]]:
    """Iterate over every item across all pages.

    ``fetch_page`` receives the current query params (a copy with ``page``
    advanced) and must return a :class:`Page`. Pages are followed until the
    API reports no next page.
    """
    base = dict(params or {})
    page_number = base.get("page") or 1
    while True:
        page_params = dict(base)
        page_params["page"] = page_number
        page = fetch_page(page_params)
        yield from page.results
        if page.next_url is None or not page.results:
            return
        page_number += 1
