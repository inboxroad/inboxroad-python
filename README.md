# inboxroad-python

Unofficial Python SDK for the [Inboxroad Web API](https://webapi.inboxroad.com/overview/), covering both versions:

- **v1 Sending API** — send email, retrieve bounces and complaints.
- **v2 Contacts API** — manage contact lists and contacts, and read email templates.

Both APIs use the same API token, sent via the `X-API-Key` header.

## Installation

```bash
pip install .
```

Requires Python 3.9+. Runtime dependency: `httpx`.

## Quick start

```python
from inboxroad import Inboxroad

client = Inboxroad(api_key="your-api-token")

client.messages.send(
    from_email="sender@example.com",
    from_name="Example Sender",
    to_email="recipient@example.com",
    to_name="Example Recipient",
    subject="Hello from Inboxroad",
    text="Plain-text body",
    html="<h1>HTML body</h1>",
)
```

## Features

### Sending (v1)

```python
from inboxroad.models import Attachment

result = client.messages.send(
    from_email="sender@example.com",
    to_email="recipient@example.com",
    subject="Hello",
    reply_to_email="reply@example.com",
    text="Plain-text body",
    html="<h1>HTML body</h1>",
    headers={"X-Campaign": "welcome"},
    attachments=[Attachment("report.pdf", "application/pdf", base64_data)],
)
```

### Bounces and complaints (v1)

```python
page = client.bounces.list(page=1, page_size=500, include_soft=True)

for bounce in client.bounces.iter(order="asc"):     # follows all pages
    print(bounce.uuid, bounce.rcpt, bounce.bouncecat)

for complaint in client.complaints.iter(last_id="..."):  # incremental polling
    print(complaint.rcpt, complaint.header_subject)
```

### Contact lists and contacts (v2)

```python
for contact_list in client.contacts_lists.iter():
    print(contact_list.id, contact_list.label)
    print([f.column_name for f in contact_list.sorted_fields])

created = client.contacts_lists.create(
    label="Newsletter Subscribers",
    color="#7cb7de",  # must be one of inboxroad.resources.contacts_lists.ALLOWED_COLORS
    double_opt_in={
        "enabled": True,
        "email_subject": "Please confirm your subscription",
        "sender_profile_id": "...",
        "email_template_id": "...",
        "pending_days": 7,
    },
)

contact = client.contacts.create(
    created.id,
    "john.doe@example.com",
    first_name="John",
    last_name="Doe",
    status="subscribed",
    plan="pro",  # custom fields validated against the list's schema
)
```

### Email templates (v2, read-only)

```python
templates = client.email_templates.list(categories=["newsletters"], order_by="name", ordering="asc")
usage = client.email_templates.usage(templates[0].id)  # campaigns + lists using it
```

## Rate limiting

All v2 endpoints allow 60 requests per minute per API key. The SDK:

- retries 429 responses automatically, honoring `Retry-After`;
- exposes the latest usage via `client.rate_limit` (`limit`, `remaining`, `reset_seconds`).

```python
from inboxroad.exceptions import RateLimitError

try:
    client.contacts_lists.list()
except RateLimitError as exc:
    wait = exc.retry_after  # seconds to wait, from Retry-After
```

## Error handling

All errors derive from `inboxroad.exceptions.InboxroadError`:

| Exception | HTTP | Meaning |
| --- | --- | --- |
| `APIConnectionError` | — | timeout / network failure |
| `AuthenticationError` | 401 | missing, invalid, or malformed token |
| `PermissionError` | 403 | token valid but not allowed |
| `NotFoundError` | 404 | resource does not exist |
| `ValidationError` | 400/422 | request failed validation (`exc.field_errors`) |
| `RateLimitError` | 429 | 60 req/min exceeded (`exc.retry_after`) |
| `ServerError` | 5xx | Inboxroad-side failure |

Transient failures (connection errors, 5xx, 429) are retried automatically with exponential backoff (`max_retries=2` by default; pass `max_retries=0` to disable).

## Configuration

```python
client = Inboxroad(
    api_key="your-api-token",
    base_url="https://webapi.inboxroad.com",  # default
    timeout=30.0,                             # seconds
    max_retries=2,
    backoff_factor=0.5,
    auth_style="x-api-key",                   # default; "basic" sends the
)                                             # non-standard Authorization: Basic header
```

Use as a context manager to guarantee connection cleanup:

```python
with Inboxroad(api_key) as client:
    ...
```

## Optional live tests

The suite runs fully offline by default. To also run live tests against the
real API (same pattern as the official PHP and Go SDKs), set:

```bash
INBOXROAD_API_KEY=your-token \
INBOXROAD_SEND_EMAIL_ENABLED=1 \
INBOXROAD_SEND_EMAIL_FROM_EMAIL=sender@example.com \
INBOXROAD_SEND_EMAIL_TO_EMAIL=recipient@example.com \
pytest
```

## Development

```bash
pip install -e '.[dev]'
pytest
```

## The Inboxroad SDK family

| SDK | Sending (v1) | Bounces | Complaints | Contact lists & contacts (v2) | Email templates (v2) |
| --- | --- | --- | --- | --- | --- |
| [inboxroad-python](https://github.com/inboxroad/inboxroad-python) | ✅ | ✅ | ✅ | ✅ | ✅ |
| [inboxroad-php](https://github.com/inboxroad/inboxroad-php) | ✅ | — | — | — | — |
| [inboxroad-go](https://github.com/inboxroad/inboxroad-go) | ✅ | — | — | — | — |

## API reference

- [Getting started](https://webapi.inboxroad.com/getting-started/)
- [v1 authentication](https://webapi.inboxroad.com/v1/authentication/)
- [v2 authentication & rate limits](https://webapi.inboxroad.com/v2/authentication/)
- [Bounces](https://webapi.inboxroad.com/v1/bounces/) · [Complaints](https://webapi.inboxroad.com/v1/complaints/) · [Send a message](https://webapi.inboxroad.com/v1/sending-message/)
- [Contact lists](https://webapi.inboxroad.com/v2/create-list/) · [Create contact](https://webapi.inboxroad.com/v2/add-contact/)
- [Email templates](https://webapi.inboxroad.com/v2/email-templates/)

## License

MIT
