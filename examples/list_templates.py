"""List the five newest email templates (v2, read-only endpoint).

Usage:
    INBOXROAD_API_KEY=your-token python examples/list_templates.py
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
        templates = client.email_templates.list(order_by="created_at", ordering="desc")
        for template in templates[:5]:
            print(template.id, "-", template.name, template.categories)
            print("  updated:", template.updated_at)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
