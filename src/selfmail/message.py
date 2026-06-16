# ABOUTME: The Message value object and the default-subject helper.
# ABOUTME: Backend-agnostic; backends translate a Message into their wire format.

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path


@dataclass
class Message:
    to: str
    sender: str
    subject: str
    body: str
    html: bool = False
    attachments: list[Path] = field(default_factory=list)


def default_subject() -> str:
    """Subject used when the caller gives none — a local-time stamp."""
    return datetime.now().strftime("selfmail %Y-%m-%d %H:%M")
