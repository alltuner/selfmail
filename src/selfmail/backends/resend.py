# ABOUTME: The Resend backend — sends via the official `resend` SDK and validates keys.
# ABOUTME: Translates a Message into Resend SendParams and maps SDK errors to SendError.

from __future__ import annotations

import base64
import mimetypes
from pathlib import Path
from typing import cast

import resend
import resend.exceptions

from selfmail.config import ONBOARDING_SENDER
from selfmail.errors import ConfigError, SendError
from selfmail.message import Message


class ResendBackend:
    name = "resend"

    def send(self, msg: Message, *, api_key: str) -> str:
        resend.api_key = api_key
        params: dict = {
            "from": msg.sender,
            "to": [msg.to],
            "subject": msg.subject,
        }
        body = msg.body or "(no body)"
        if msg.html:
            params["html"] = body
        else:
            params["text"] = body
        if msg.attachments:
            params["attachments"] = [_attachment(p) for p in msg.attachments]

        try:
            sent = resend.Emails.send(cast(resend.Emails.SendParams, params))
        except resend.exceptions.ResendError as exc:
            raise SendError(_describe(exc, msg)) from exc
        return sent["id"]

    def verify(self, *, api_key: str) -> bool:
        """True if the key authenticates. A Sending-access key can't list resources,
        so a restriction error still means the key is valid — only an invalid-key
        error means it isn't."""
        resend.api_key = api_key
        try:
            resend.ApiKeys.list()
        except resend.exceptions.InvalidApiKeyError:
            return False
        except resend.exceptions.ResendError:
            # Authenticated but not permitted to list (e.g. a Sending-access key).
            return True
        return True


def _attachment(path: Path) -> dict:
    if not path.is_file():
        raise ConfigError(f"attachment not found: {path}")
    content = base64.b64encode(path.read_bytes()).decode()
    item = {"filename": path.name, "content": content}
    guessed, _ = mimetypes.guess_type(path.name)
    if guessed:
        item["content_type"] = guessed
    return item


def _describe(exc: resend.exceptions.ResendError, msg: Message) -> str:
    code = getattr(exc, "code", "")
    text = str(exc)
    detail = f"Resend error {code}: {text}" if code else f"Resend error: {text}"
    if str(code) == "403" and msg.sender == ONBOARDING_SENDER:
        detail += (
            "\nThe shared sender only delivers to your own account address. "
            "Run `selfmail init --domain` to send from your own domain."
        )
    return detail
