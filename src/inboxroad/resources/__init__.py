"""Resource clients grouped by API area."""

from .contacts import ContactsResource
from .contacts_lists import ContactsListsResource
from .email_templates import EmailTemplatesResource
from .messages import MessagesResource

__all__ = [
    "ContactsResource",
    "ContactsListsResource",
    "EmailTemplatesResource",
    "MessagesResource",
]
