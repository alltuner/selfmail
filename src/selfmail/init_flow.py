# ABOUTME: The guided `selfmail init` — paste a Resend key, prove a real send, persist.
# ABOUTME: Models Stripe's interactive login since Resend has no OAuth/key provisioning.

from __future__ import annotations

import contextlib
import sys
import webbrowser
from getpass import getpass

from selfmail import config
from selfmail.backends import get_backend
from selfmail.errors import ConfigError
from selfmail.message import Message

KEY_URL = "https://resend.com/api-keys?new=true"
_MAX_ATTEMPTS = 3


def run_init(*, force: bool = False, domain: bool = False) -> int:
    backend = get_backend()
    existing = config.resolve()
    if not force and existing.api_key and backend.verify(api_key=existing.api_key):
        print(f"already configured (to={existing.to}). Use --force to redo.")
        return 0

    print("Create a Resend API key with **Sending access** (least privilege):")
    print(f"  {KEY_URL}")
    _maybe_open(KEY_URL)

    to = _prompt_recipient(existing.to)

    key = ""
    for attempt in range(1, _MAX_ATTEMPTS + 1):
        key = getpass("Paste your Resend API key: ").strip()
        if not key:
            print("  (nothing pasted)")
            continue
        # The test send both validates the key and proves the pipeline end-to-end.
        sent = _test_send(backend, key, to)
        if sent:
            break
        if attempt < _MAX_ATTEMPTS:
            print("  Let's try again.")
    else:
        raise ConfigError("could not verify the API key after several attempts")

    sender = _prompt_sender()

    path = config.save(api_key=key, to=to, sender=sender)
    print(f"\nSaved to {path}. Check your inbox — selfmail just emailed you.")
    print("For CI, set RESEND_API_KEY / SELFMAIL_TO / SELFMAIL_FROM instead of the file.")
    if domain:
        _domain_hint()
    return 0


def _prompt_recipient(current: str | None) -> str:
    suffix = f" [{current}]" if current else ""
    to = input(f"Your email — where selfmail sends{suffix}: ").strip() or (current or "")
    if not to:
        raise ConfigError("a recipient email is required")
    return to


def _prompt_sender() -> str:
    print(
        "\nWhich address should selfmail send from?\n"
        f"  - {config.ONBOARDING_SENDER} (Resend's shared test sender) only delivers\n"
        "    to your own address — fine for emailing just yourself.\n"
        "  - To email anyone, verify your own domain (`selfmail init --domain`)\n"
        "    and enter e.g. you@yourdomain.com."
    )
    return input(f"Send from [{config.ONBOARDING_SENDER}]: ").strip() or config.ONBOARDING_SENDER


def _test_send(backend, key: str, to: str) -> bool:
    # Always test with the shared sender — it is guaranteed to self-deliver with no DNS.
    msg = Message(
        to=to,
        sender=config.ONBOARDING_SENDER,
        subject="selfmail is set up ✓",
        body="If you're reading this, selfmail can email you. That's the whole tool.",
    )
    try:
        backend.send(msg, api_key=key)
    except Exception as exc:  # noqa: BLE001 — surface any failure and re-prompt
        print(f"  {exc}", file=sys.stderr)
        return False
    return True


def _maybe_open(url: str) -> None:
    if sys.stdout.isatty():
        # Opening a browser is best-effort; never fail init over it.
        with contextlib.suppress(Exception):
            webbrowser.open(url)


def _domain_hint() -> None:
    print(
        "\nTo send from your own domain (and to anyone, not just yourself):\n"
        "  Resend → Domains → Add → 'Sign in to Cloudflare' (Domain Connect)\n"
        "  auto-creates the MX/SPF/DKIM records, verifies in minutes.\n"
        "  Then set `from` to e.g. agent@yourdomain.com."
    )
