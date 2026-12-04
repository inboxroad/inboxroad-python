from __future__ import annotations

from typing import Any, Dict, Tuple

import httpx

from conftest import json_body

from inboxroad.models import EmailTemplate

TEMPLATE = {
    "id": "7d1f0a2b-3c4d-5e6f-7a8b-9c0d1e2f3a4b",
    "name": "Welcome – Newsletter",
    "html": "<html><body>Welcome aboard!</body></html>",
    "text_content": "Welcome aboard!",
    "json_data": {"body": {"rows": []}},
    "template_type": "unlayer",
    "categories": ["newsletters"],
    "created_at": "2026-05-01T08:30:00Z",
    "updated_at": "2026-05-12T10:15:00Z",
}


def test_list_templates_parses_models(client_factory, recorded) -> None:
    def handler(request: httpx.Request) -> Tuple[int, Dict[str, str], Any]:
        recorded.append(request)
        return 200, {}, [TEMPLATE]

    client = client_factory(handler)
    templates = client.email_templates.list(
        categories=["newsletters", "transactional"], order_by="name", ordering="asc"
    )

    assert len(templates) == 1
    template = templates[0]
    assert isinstance(template, EmailTemplate)
    assert template.name == "Welcome – Newsletter"
    assert template.categories == ["newsletters"]
    assert template.template_type == "unlayer"

    request = recorded[0]
    assert request.url.path == "/api/v2/email-templates/"
    assert request.url.params.get_list("categories") == ["newsletters", "transactional"]
    assert request.url.params["order_by"] == "name"
    assert request.url.params["ordering"] == "asc"


def test_list_templates_without_filters(client_factory, recorded) -> None:
    def handler(request: httpx.Request) -> Tuple[int, Dict[str, str], Any]:
        recorded.append(request)
        return 200, {}, [TEMPLATE]

    client = client_factory(handler)
    client.email_templates.list()
    assert dict(recorded[0].url.params) == {}


def test_usage_endpoint(client_factory, recorded) -> None:
    def handler(request: httpx.Request) -> Tuple[int, Dict[str, str], Any]:
        recorded.append(request)
        return 200, {}, {"campaigns": [], "contact_lists": [{"id": "bp-1"}]}

    client = client_factory(handler)
    usage = client.email_templates.usage("7d1f0a2b-3c4d-5e6f-7a8b-9c0d1e2f3a4b")

    assert usage["contact_lists"] == [{"id": "bp-1"}]
    assert recorded[0].url.path == "/api/v2/email-templates/7d1f0a2b-3c4d-5e6f-7a8b-9c0d1e2f3a4b/usage/"
