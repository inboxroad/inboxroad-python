"""Send a message through the Inboxroad v1 Sending API.

Usage:
    INBOXROAD_API_KEY=your-token python examples/send_email.py
"""

import os
import sys

from inboxroad import Inboxroad
from inboxroad.exceptions import InboxroadError


def main() -> int:
    api_key = os.environ.get("INBOXROAD_API_KEY")
    if not api_key:
        print("Set INBOXROAD_API_KEY first.", file=sys.stderr)
        return 1

    with Inboxroad(api_key) as client:
        result = client.messages.send(
            from_email="sender@example.com",
            from_name="Example Sender",
            to_email="recipient@example.com",
            to_name="Example Recipient",
            subject="Hello from Inboxroad",
            text="Plain-text body",
            html="<h1>HTML body</h1>",
        )
        print("Sent:", result)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
