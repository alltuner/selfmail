# ABOUTME: The shared send path used by both the CLI and the MCP server.
# ABOUTME: Resolves config, builds a Message, and dispatches to the backend.

from __future__ import annotations

from pathlib import Path

from selfmail import config
from selfmail.backends import get_backend
from selfmail.errors import ConfigError
from selfmail.message import Message, default_subject


def send_email(
    *,
    body: str,
    subject: str | None = None,
    to: str | None = None,
    sender: str | None = None,
    html: bool = False,
    attachments: list[Path] | None = None,
) -> tuple[str, str]:
    """Resolve config, send, and return (message_id, recipient)."""
    cfg = config.resolve(to=to, sender=sender)
    if not cfg.api_key:
        raise ConfigError("no Resend API key — run `selfmail init` (or set RESEND_API_KEY)")
    if not cfg.to:
        raise ConfigError("no recipient — run `selfmail init` or pass --to")
    if not cfg.sender:
        raise ConfigError("no sender — run `selfmail init`, or set --from / SELFMAIL_FROM")

    msg = Message(
        to=cfg.to,
        sender=cfg.sender,
        subject=subject or default_subject(),
        body=body,
        html=html,
        attachments=attachments or [],
    )
    message_id = get_backend().send(msg, api_key=cfg.api_key)
    return message_id, cfg.to
