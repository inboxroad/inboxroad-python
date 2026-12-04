from __future__ import annotations

from typing import Any, Dict, Tuple

import httpx
import pytest

from inboxroad import Inboxroad


def bounce_page(results: list, next_url: str | None = None) -> Dict[str, Any]:
    return {"count": len(results) * 2, "next": next_url, "previous": None, "results": results}


def test_bounces_list_parses_models(client_factory, recorded) -> None:
    def handler(request: httpx.Request) -> Tuple[int, Dict[str, str], Any]:
        recorded.append(request)
        return 200, {}, bounce_page([
            {"uuid": "u1", "timelogged": 1700000000, "bounce_type": "h", "rcpt": "x@example.com"},
        ])

    client = client_factory(handler)
    page = client.bounces.list(order="asc", page=2, page_size=500)

    assert page.count == 2
    assert page.results[0]["uuid"] == "u1"
    request = recorded[0]
    assert request.url.path == "/api/v1/bounces"
    assert request.url.params["order"] == "asc"
    assert request.url.params["page"] == "2"
    assert request.url.params["page_size"] == "500"


def test_bounces_include_soft_flag(client_factory, recorded) -> None:
    def handler(request: httpx.Request) -> Tuple[int, Dict[str, str], Any]:
        recorded.append(request)
        return 200, {}, bounce_page([])

    client = client_factory(handler)
    client.bounces.list(include_soft=True)
    assert recorded[0].url.params["include_soft"] == "1"

    client.bounces.list()
    assert "include_soft" not in recorded[1].url.params


def test_bounces_iter_follows_pagination(client_factory, recorded) -> None:
    calls = {"n": 0}

    def handler(request: httpx.Request) -> Tuple[int, Dict[str, str], Any]:
        recorded.append(request)
        calls["n"] += 1
        if calls["n"] == 1:
            return 200, {}, bounce_page([{"uuid": "u1"}], next_url="https://webapi.inboxroad.com/api/v1/bounces?page=2")
        return 200, {}, bounce_page([{"uuid": "u2"}], next_url=None)

    client = client_factory(handler)
    uuids = [b.uuid for b in client.bounces.iter()]

    assert uuids == ["u1", "u2"]
    assert recorded[1].url.params["page"] == "2"


def test_bounces_model_fields(client_factory) -> None:
    def handler(request: httpx.Request) -> Tuple[int, Dict[str, str], Any]:
        return 200, {}, bounce_page([
            {"uuid": "u1", "bounce_type": "s", "rcpt": "a@example.com", "orig": "m@example.com",
             "dsndiag": "550", "bouncecat": "mailbox-full", "header_from": "From: m@example.com",
             "extra_fields": {"campaign": "q3"}},
        ])

    client = client_factory(handler)
    bounces = client.bounces.list_records()
    b = bounces[0]
    assert b.bounce_type == "s"
    assert b.rcpt == "a@example.com"
    assert b.bouncecat == "mailbox-full"
    assert b.extra_fields == {"campaign": "q3"}


def test_complaints_endpoint_and_parsing(client_factory, recorded) -> None:
    def handler(request: httpx.Request) -> Tuple[int, Dict[str, str], Any]:
        recorded.append(request)
        return 200, {}, {"count": 1, "next": None, "previous": None, "results": [
            {"uuid": "c1", "rcpt": "x@example.com", "header_subject": "Hi", "header_from": "From: m@example.com"}
        ]}

    client = client_factory(handler)
    complaints = client.complaints.list_records(last_id="abc")

    assert recorded[0].url.path == "/api/v1/fbl"
    assert recorded[0].url.params["last_id"] == "abc"
    assert complaints[0].uuid == "c1"
    assert complaints[0].header_subject == "Hi"


def test_plain_array_responses_supported(client_factory) -> None:
    def handler(request: httpx.Request) -> Tuple[int, Dict[str, str], Any]:
        return 200, {}, [{"uuid": "u1"}]

    client = client_factory(handler)
    page = client.bounces.list()
    assert page.results == [{"uuid": "u1"}]
