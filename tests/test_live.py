"""Optional live tests against the real Inboxroad API.

These tests are skipped unless explicitly enabled with environment variables,
mirroring the pattern used by the official PHP and Go SDKs:

    INBOXROAD_API_KEY=<token>
    INBOXROAD_SEND_EMAIL_ENABLED=1
    INBOXROAD_SEND_EMAIL_FROM_EMAIL=sender@example.com
    INBOXROAD_SEND_EMAIL_TO_EMAIL=recipient@example.com

Without them the suite runs fully offline.
"""

from __future__ import annotations

import os

import pytest

from inboxroad import Inboxroad
from inboxroad.exceptions import InboxroadError

SEND_ENABLED = os.environ.get("INBOXROAD_SEND_EMAIL_ENABLED") == "1"
API_KEY = os.environ.get("INBOXROAD_API_KEY")
FROM_EMAIL = os.environ.get("INBOXROAD_SEND_EMAIL_FROM_EMAIL")
TO_EMAIL = os.environ.get("INBOXROAD_SEND_EMAIL_TO_EMAIL")

pytestmark = pytest.mark.skipif(
    not (SEND_ENABLED and API_KEY and FROM_EMAIL and TO_EMAIL),
    reason="live tests disabled; set INBOXROAD_SEND_EMAIL_ENABLED=1 plus "
    "INBOXROAD_API_KEY, INBOXROAD_SEND_EMAIL_FROM_EMAIL and "
    "INBOXROAD_SEND_EMAIL_TO_EMAIL to enable",
)


def test_send_live_email() -> None:
    with Inboxroad(API_KEY) as client:
        result = client.messages.send(
            from_email=FROM_EMAIL,
            from_name="inboxroad-python live test",
            to_email=TO_EMAIL,
            to_name="Inboxroad Live Test",
            subject="inboxroad-python live test",
            text="This is a test sent via the Inboxroad Python SDK.",
            html="<b>This is a test sent via the Inboxroad Python SDK.</b>",
        )
        assert result


def test_list_live_email_templates() -> None:
    with Inboxroad(API_KEY) as client:
        templates = client.email_templates.list()
        assert isinstance(templates, list)


def test_list_live_contact_lists() -> None:
    with Inboxroad(API_KEY) as client:
        try:
            list(client.contacts_lists.iter(page_size=5))
        except InboxroadError:
            pytest.fail("contact lists endpoint raised an InboxroadError")
