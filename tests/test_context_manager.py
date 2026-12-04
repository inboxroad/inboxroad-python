from __future__ import annotations

from inboxroad import Inboxroad


def test_client_exposes_all_resources() -> None:
    client = Inboxroad("k")
    for name in ("messages", "bounces", "complaints", "contacts_lists", "contacts", "email_templates"):
        assert hasattr(client, name), name
    client.close()


def test_context_manager_closes() -> None:
    with Inboxroad("k") as client:
        assert client.messages is not None
