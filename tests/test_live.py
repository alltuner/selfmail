# ABOUTME: Opt-in real-API end-to-end test — actually sends one email via Resend.
# ABOUTME: Skipped unless SELFMAIL_LIVE_TEST=1 with a real RESEND_API_KEY (no mocks).

import os

import pytest

# Capture at import time, before the isolated_env fixture clears these vars.
_LIVE = os.environ.get("SELFMAIL_LIVE_TEST")
_KEY = os.environ.get("RESEND_API_KEY")
_TO = os.environ.get("SELFMAIL_LIVE_TO") or os.environ.get("SELFMAIL_TO")
_FROM = os.environ.get("SELFMAIL_FROM")


@pytest.mark.skipif(
    not (_LIVE and _KEY and _TO),
    reason="set SELFMAIL_LIVE_TEST=1, RESEND_API_KEY, and SELFMAIL_LIVE_TO to run",
)
def test_live_self_send():
    from selfmail.backends.resend import ResendBackend
    from selfmail.config import ONBOARDING_SENDER
    from selfmail.message import Message

    assert _KEY is not None and _TO is not None
    # Use a verified sender if given (SELFMAIL_FROM); else the shared onboarding
    # sender, which only delivers to the account's own address.
    msg = Message(
        to=_TO,
        sender=_FROM or ONBOARDING_SENDER,
        subject="selfmail live test",
        body="Real end-to-end send from the selfmail test suite.",
    )
    message_id = ResendBackend().send(msg, api_key=_KEY)
    assert message_id
