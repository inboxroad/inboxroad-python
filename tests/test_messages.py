from __future__ import annotations

from typing import Any, Dict, Tuple

import httpx
import pytest

from conftest import json_body

from inboxroad.models import Attachment


def test_send_message_posts_full_payload(client_factory, recorded) -> None:
    def handler(request: httpx.Request) -> Tuple[int, Dict[str, str], Any]:
        recorded.append(request)
        return 200, {}, {"id": "msg-1", "success": True}

    client = client_factory(handler)
    result = client.messages.send(
        from_email="sender@example.com",
        from_name="Example Sender",
        to_email="recipient@example.com",
        to_name="Example Recipient",
        reply_to_email="reply@example.com",
        subject="Hello",
        text="plain",
        html="<h1>hi</h1>",
        headers={"X-Custom": "1"},
        attachments=[Attachment("report.pdf", "application/pdf", "aGVsbG8=")],
    )

    assert result == {"id": "msg-1", "success": True}
    request = recorded[0]
    assert request.method == "POST"
    assert request.url.path == "/api/v1/messages"
    assert request.headers["X-API-Key"] == "test-api-key"
    body = json_body(request)
    assert body["from_email"] == "sender@example.com"
    assert body["to_name"] == "Example Recipient"
    assert body["reply_to_email"] == "reply@example.com"
    assert body["html"] == "<h1>hi</h1>"
    assert body["headers"] == {"X-Custom": "1"}
    assert body["attachments"] == [
        {"filename": "report.pdf", "mime_type": "application/pdf", "file_data": "aGVsbG8="}
    ]


def test_send_omits_unset_optional_fields(client_factory, recorded) -> None:
    def handler(request: httpx.Request) -> Tuple[int, Dict[str, str], Any]:
        recorded.append(request)
        return 200, {}, {}

    client = client_factory(handler)
    client.messages.send(from_email="a@example.com", to_email="b@example.com", subject="s", text="t")

    body = json_body(recorded[0])
    assert body == {"from_email": "a@example.com", "to_email": "b@example.com", "subject": "s", "text": "t"}


def test_send_message_model(client_factory, recorded) -> None:
    def handler(request: httpx.Request) -> Tuple[int, Dict[str, str], Any]:
        recorded.append(request)
        return 200, {}, {}

    client = client_factory(handler)
    from inboxroad.models import Message

    client.messages.send_message(
        Message(from_email="a@example.com", to_email="b@example.com", subject="s", html="<b>hi</b>")
    )
    body = json_body(recorded[0])
    assert body["html"] == "<b>hi</b>"


def test_invalid_api_key_rejected() -> None:
    with pytest.raises(ValueError):
        from inboxroad import Inboxroad

        Inboxroad("")
