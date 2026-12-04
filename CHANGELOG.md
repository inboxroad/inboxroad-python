# Changelog

All notable changes to this project will be documented in this file.
The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/)
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added

- `auth_style="basic"` option to authenticate with the non-standard
  `Authorization: Basic <token>` header (the default remains the recommended
  `X-API-Key` header).
- Optional live tests gated behind `INBOXROAD_SEND_EMAIL_ENABLED` and related
  environment variables, mirroring the PHP and Go SDKs.
- GitHub Actions CI running the test suite on Python 3.9–3.13.
- SDK family coverage table in the README.

## [0.1.0] - 2026-12-04

### Added

- `Inboxroad` client with `X-API-Key` authentication for both the v1 and v2 APIs.
- v1 Sending API: `messages.send`, `bounces.list`/`iter`, `complaints.list`/`iter`.
- v2 Contacts API: `contacts_lists.list`/`iter`/`get`/`create`, `contacts.create`,
  `email_templates.list`/`usage`.
- Typed models (`Message`, `Bounce`, `Complaint`, `Contact`, `ContactList`,
  `ListField`, `EmailTemplate`, `Attachment`) with raw-payload access.
- Automatic pagination following for DRF-style list endpoints.
- Retry with backoff on connection errors and 5xx; 429 handling honoring `Retry-After`.
- Rate-limit snapshot via `client.rate_limit`.
- Typed exception hierarchy (`InboxroadError` and subclasses).
