# ABOUTME: The Backend protocol and the resolver — a seam for a future provider.
# ABOUTME: Only one backend ships today (Resend); do not add a second without a decision.

from __future__ import annotations

from typing import Protocol

from selfmail.errors import ConfigError
from selfmail.message import Message


class Backend(Protocol):
    name: str

    def send(self, msg: Message, *, api_key: str) -> str:
        """Send the message; return the provider's message id."""
        ...

    def verify(self, *, api_key: str) -> bool:
        """Cheap auth check used by `doctor` and `init`."""
        ...


def get_backend(name: str = "resend") -> Backend:
    if name == "resend":
        from selfmail.backends.resend import ResendBackend

        return ResendBackend()
    raise ConfigError(f"unknown backend: {name!r}")
