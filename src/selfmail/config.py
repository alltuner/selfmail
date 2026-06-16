# ABOUTME: Config resolution (flag > env > TOML file) and chmod-600 persistence.
# ABOUTME: The single source of truth for the recipient, sender, and Resend API key.

from __future__ import annotations

import os
import tomllib
from dataclasses import dataclass
from pathlib import Path

import tomli_w

# Resend's shared test sender. It only delivers to the account's own address, so it is
# used solely for the one-off `init` test send and as an explicit opt-in for self-only
# use. It is deliberately NOT a silent default — the sender always comes from config.
ONBOARDING_SENDER = "onboarding@resend.dev"


@dataclass
class Config:
    api_key: str | None
    to: str | None
    sender: str | None


def config_path() -> Path:
    """Resolve the config file path: $SELFMAIL_CONFIG, else $XDG_CONFIG_HOME, else ~/.config."""
    override = os.environ.get("SELFMAIL_CONFIG")
    if override:
        return Path(override).expanduser()
    base = os.environ.get("XDG_CONFIG_HOME")
    root = Path(base).expanduser() if base else Path.home() / ".config"
    return root / "selfmail" / "config.toml"


def load_file() -> dict:
    path = config_path()
    if not path.is_file():
        return {}
    with path.open("rb") as fh:
        return tomllib.load(fh)


def resolve(
    *,
    to: str | None = None,
    sender: str | None = None,
    api_key: str | None = None,
) -> Config:
    """Merge explicit args, environment, and the config file (in that priority)."""
    data = load_file()
    resend_section = data.get("resend", {})

    api_key = api_key or os.environ.get("RESEND_API_KEY") or resend_section.get("api_key")
    to = to or os.environ.get("SELFMAIL_TO") or data.get("to")
    sender = sender or os.environ.get("SELFMAIL_FROM") or data.get("from")

    return Config(api_key=api_key, to=to, sender=sender)


def save(*, api_key: str, to: str, sender: str) -> Path:
    """Write the config file with 0600 permissions and return its path."""
    path = config_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = {"to": to, "from": sender, "resend": {"api_key": api_key}}
    # Create with restrictive permissions before writing any secret.
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "wb") as fh:
        fh.write(tomli_w.dumps(payload).encode())
    os.chmod(path, 0o600)
    return path
