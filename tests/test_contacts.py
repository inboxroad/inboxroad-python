from __future__ import annotations

from typing import Any, Dict, Tuple

import httpx

from conftest import json_body

from inboxroad.models import ContactList


def test_create_contact_list_posts_fields(client_factory, recorded) -> None:
    def handler(request: httpx.Request) -> Tuple[int, Dict[str, str], Any]:
        recorded.append(request)
        return 200, {}, {"id": "bp-1", "label": "Newsletter", "color": "#7cb7de"}

    client = client_factory(handler)
    created = client.contacts_lists.create(
        label="Newsletter",
        color="#7cb7de",
        description="Main list",
        double_opt_in={"enabled": True, "email_subject": "Confirm", "sender_profile_id": "sp", "email_template_id": "et"},
    )

    assert isinstance(created, ContactList)
    assert created.id == "bp-1"
    request = recorded[0]
    assert request.method == "POST"
    assert request.url.path == "/api/v2/contacts-lists/"
    body = json_body(request)
    assert body["label"] == "Newsletter"
    assert body["color"] == "#7cb7de"
    assert body["double_opt_in"]["enabled"] is True
    assert "description" in body


def test_create_contact_list_omits_none_fields(client_factory, recorded) -> None:
    def handler(request: httpx.Request) -> Tuple[int, Dict[str, str], Any]:
        recorded.append(request)
        return 200, {}, {}

    client = client_factory(handler)
    client.contacts_lists.create(label="L", color="#065358")
    body = json_body(recorded[0])
    assert body == {"label": "L", "color": "#065358"}


def test_get_contact_list_parses_fields_schema(client_factory) -> None:
    def handler(request: httpx.Request) -> Tuple[int, Dict[str, str], Any]:
        return 200, {}, {
            "id": "bp-1",
            "label": "Newsletter",
            "sorted_fields": [
                {"id": "f1", "column_name": "email", "data_type": "email", "required": True, "unique": True},
                {"id": "f2", "column_name": "plan", "data_type": "string", "required": False},
            ],
        }

    client = client_factory(handler)
    contact_list = client.contacts_lists.get("bp-1")

    assert contact_list.id == "bp-1"
    assert [f.column_name for f in contact_list.sorted_fields] == ["email", "plan"]
    assert contact_list.sorted_fields[0].required is True


def test_create_contact_sends_custom_fields(client_factory, recorded) -> None:
    def handler(request: httpx.Request) -> Tuple[int, Dict[str, str], Any]:
        recorded.append(request)
        return 200, {}, {"id": 4821, "email": "john.doe@example.com", "plan": "pro", "ip": "1.2.3.4"}

    client = client_factory(handler)
    contact = client.contacts.create(
        "bp-1",
        "john.doe@example.com",
        first_name="John",
        last_name="Doe",
        status="subscribed",
        plan="pro",
    )

    assert contact.id == 4821
    assert contact.email == "john.doe@example.com"
    assert contact.get("plan") == "pro"
    request = recorded[0]
    assert request.url.path == "/api/v2/contacts-lists/bp-1/contacts/"
    body = json_body(request)
    assert body == {
        "email": "john.doe@example.com",
        "first_name": "John",
        "last_name": "Doe",
        "status": "subscribed",
        "plan": "pro",
    }


def test_contact_lists_iter_handles_paginated_and_plain(client_factory, recorded) -> None:
    def handler(request: httpx.Request) -> Tuple[int, Dict[str, str], Any]:
        recorded.append(request)
        return 200, {}, [{"id": "bp-1"}, {"id": "bp-2"}]

    client = client_factory(handler)
    ids = [c.id for c in client.contacts_lists.iter()]
    assert ids == ["bp-1", "bp-2"]
