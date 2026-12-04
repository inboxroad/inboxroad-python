"""Typed models for the objects returned by the Inboxroad API.

Each model exposes its documented fields as attributes and keeps the raw API
payload available via ``.raw`` so nothing is lost.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional


@dataclass
class Attachment:
    """A base64-encoded file attachment for an outgoing message."""

    filename: str
    mime_type: str
    file_data: str

    def to_dict(self) -> Dict[str, Any]:
        return {"filename": self.filename, "mime_type": self.mime_type, "file_data": self.file_data}


@dataclass
class Message:
    """An outgoing v1 message (POST /api/v1/messages).

    At least one of ``text`` / ``html`` should be provided.
    """

    from_email: str
    to_email: str
    subject: str
    from_name: Optional[str] = None
    to_name: Optional[str] = None
    reply_to_email: Optional[str] = None
    reply_to_name: Optional[str] = None
    text: Optional[str] = None
    html: Optional[str] = None
    headers: Optional[Dict[str, str]] = None
    attachments: Optional[List[Attachment]] = None

    def to_dict(self) -> Dict[str, Any]:
        payload: Dict[str, Any] = {
            "from_email": self.from_email,
            "to_email": self.to_email,
            "subject": self.subject,
        }
        for key in ("from_name", "to_name", "reply_to_email", "reply_to_name", "text", "html"):
            value = getattr(self, key)
            if value is not None:
                payload[key] = value
        if self.headers:
            payload["headers"] = self.headers
        if self.attachments:
            payload["attachments"] = [a.to_dict() for a in self.attachments]
        return payload


@dataclass
class Bounce:
    """One bounce event from GET /api/v1/bounces."""

    uuid: str
    timelogged: Optional[int] = None
    bounce_type: Optional[str] = None
    sync_type: Optional[str] = None
    rcpt: Optional[str] = None
    orig: Optional[str] = None
    dsndiag: Optional[str] = None
    bouncecat: Optional[str] = None
    header_from: Optional[str] = None
    extra_fields: Optional[Dict[str, Any]] = None
    raw: Dict[str, Any] = field(default_factory=dict, repr=False)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Bounce":
        return cls(
            uuid=data.get("uuid", ""),
            timelogged=data.get("timelogged"),
            bounce_type=data.get("bounce_type"),
            sync_type=data.get("sync_type"),
            rcpt=data.get("rcpt"),
            orig=data.get("orig"),
            dsndiag=data.get("dsndiag"),
            bouncecat=data.get("bouncecat"),
            header_from=data.get("header_from"),
            extra_fields=data.get("extra_fields"),
            raw=data,
        )


@dataclass
class Complaint:
    """One complaint (feedback-loop) event from GET /api/v1/fbl."""

    uuid: str
    timelogged: Optional[int] = None
    rcpt: Optional[str] = None
    orig: Optional[str] = None
    header_subject: Optional[str] = None
    header_from: Optional[str] = None
    header_return_path: Optional[str] = None
    header_list_unsubscribe: Optional[str] = None
    extra_fields: Optional[Dict[str, Any]] = None
    raw: Dict[str, Any] = field(default_factory=dict, repr=False)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Complaint":
        return cls(
            uuid=data.get("uuid", ""),
            timelogged=data.get("timelogged"),
            rcpt=data.get("rcpt"),
            orig=data.get("orig"),
            header_subject=data.get("header_subject"),
            header_from=data.get("header_from"),
            header_return_path=data.get("header_return_path"),
            header_list_unsubscribe=data.get("header_list_unsubscribe"),
            extra_fields=data.get("extra_fields"),
            raw=data,
        )


@dataclass
class ListField:
    """One column of a contacts list's field schema (``sorted_fields``)."""

    id: str
    label: Optional[str] = None
    column_name: Optional[str] = None
    data_type: Optional[str] = None
    required: Optional[bool] = None
    unique: Optional[bool] = None
    default: Optional[Any] = None
    choices: Optional[List[Any]] = None
    max_length: Optional[int] = None
    read_only: Optional[bool] = None
    pattern: Optional[str] = None
    raw: Dict[str, Any] = field(default_factory=dict, repr=False)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ListField":
        return cls(
            id=data.get("id", ""),
            label=data.get("label"),
            column_name=data.get("column_name"),
            data_type=data.get("data_type"),
            required=data.get("required"),
            unique=data.get("unique"),
            default=data.get("default"),
            choices=data.get("choices"),
            max_length=data.get("max_length"),
            read_only=data.get("read_only"),
            pattern=data.get("pattern"),
            raw=data,
        )


@dataclass
class ContactList:
    """A contacts list (blueprint) from the v2 Contacts API."""

    id: str
    label: Optional[str] = None
    color: Optional[str] = None
    description: Optional[str] = None
    sorted_fields: List[ListField] = field(default_factory=list)
    unsub_success_redirect_url: Optional[str] = None
    unsub_failed_redirect_url: Optional[str] = None
    welcome_on_embed_form_subscribe: Optional[bool] = None
    welcome_on_single_contact_add: Optional[bool] = None
    welcome_email_subject: Optional[str] = None
    welcome_email_template: Optional[Dict[str, Any]] = None
    welcome_sender_profile: Optional[Dict[str, Any]] = None
    double_opt_in: Optional[Dict[str, Any]] = None
    raw: Dict[str, Any] = field(default_factory=dict, repr=False)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ContactList":
        return cls(
            id=data.get("id", ""),
            label=data.get("label"),
            color=data.get("color"),
            description=data.get("description"),
            sorted_fields=[ListField.from_dict(f) for f in data.get("sorted_fields") or []],
            unsub_success_redirect_url=data.get("unsub_success_redirect_url"),
            unsub_failed_redirect_url=data.get("unsub_failed_redirect_url"),
            welcome_on_embed_form_subscribe=data.get("welcome_on_embed_form_subscribe"),
            welcome_on_single_contact_add=data.get("welcome_on_single_contact_add"),
            welcome_email_subject=data.get("welcome_email_subject"),
            welcome_email_template=data.get("welcome_email_template"),
            welcome_sender_profile=data.get("welcome_sender_profile"),
            double_opt_in=data.get("double_opt_in"),
            raw=data,
        )


@dataclass
class Contact:
    """A contact in a contacts list."""

    id: Optional[int] = None
    email: Optional[str] = None
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    status: Optional[str] = None
    created_at: Optional[str] = None
    raw: Dict[str, Any] = field(default_factory=dict, repr=False)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Contact":
        known = {"id", "email", "first_name", "last_name", "status", "created_at"}
        return cls(
            id=data.get("id"),
            email=data.get("email"),
            first_name=data.get("first_name"),
            last_name=data.get("last_name"),
            status=data.get("status"),
            created_at=data.get("created_at"),
            raw={k: v for k, v in data.items() if k not in known},
        )

    def get(self, column: str) -> Any:
        """Return a custom-field value by column name, or ``None``."""
        return self.raw.get(column)


@dataclass
class EmailTemplate:
    """A read-only email template built in the Inboxroad template builder."""

    id: str
    name: Optional[str] = None
    html: Optional[str] = None
    text_content: Optional[str] = None
    json_data: Optional[Dict[str, Any]] = None
    template_type: Optional[str] = None
    categories: List[str] = field(default_factory=list)
    created_at: Optional[str] = None
    updated_at: Optional[str] = None
    raw: Dict[str, Any] = field(default_factory=dict, repr=False)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "EmailTemplate":
        return cls(
            id=data.get("id", ""),
            name=data.get("name"),
            html=data.get("html"),
            text_content=data.get("text_content"),
            json_data=data.get("json_data"),
            template_type=data.get("template_type"),
            categories=data.get("categories") or [],
            created_at=data.get("created_at"),
            updated_at=data.get("updated_at"),
            raw=data,
        )
