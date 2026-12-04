"""Incrementally poll hard bounces and complaints.

`last_id` makes the API return only records strictly newer than that record,
which suits periodic polling jobs.

Usage:
    INBOXROAD_API_KEY=your-token python examples/poll_feedback.py
"""

import os
import sys

from inboxroad import Inboxroad
from inboxroad.exceptions import InboxroadError, RateLimitError


def main() -> int:
    api_key = os.environ.get("INBOXROAD_API_KEY")
    if not api_key:
        print("Set INBOXROAD_API_KEY first.", file=sys.stderr)
        return 1

    last_bounce_id = os.environ.get("INBOXROAD_LAST_BOUNCE_ID")

    try:
        with Inboxroad(api_key) as client:
            for bounce in client.bounces.iter(last_id=last_bounce_id, order="asc"):
                print("bounce:", bounce.rcpt, bounce.bounce_type, bounce.bouncecat)

            for complaint in client.complaints.iter(order="asc"):
                print("complaint:", complaint.rcpt, complaint.header_subject)

    except RateLimitError as exc:
        print(f"Rate limited; retry in {exc.retry_after}s", file=sys.stderr)
        return 2
    except InboxroadError as exc:
        print("API error:", exc, file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
