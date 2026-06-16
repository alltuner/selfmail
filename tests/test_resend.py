# ABOUTME: Tests for the Resend backend — payload shape, attachments, error mapping, verify.
# ABOUTME: Mocks the resend SDK boundary only; asserts our translation logic.

import base64

import pytest
import resend
import resend.exceptions

from selfmail.backends.resend import ResendBackend
from selfmail.config import ONBOARDING_SENDER
from selfmail.errors import SendError
from selfmail.message import Message


@pytest.fixture
def capture_send(monkeypatch):
    captured = {}

    def fake_send(params, options=None):
        captured["params"] = params
        captured["api_key"] = resend.api_key
        return {"id": "em_123"}

    monkeypatch.setattr(resend.Emails, "send", fake_send)
    return captured


def test_send_builds_text_payload(capture_send):
    msg = Message(to="me@x.test", sender="from@x.test", subject="hi", body="hello")
    mid = ResendBackend().send(msg, api_key="re_abc")
    assert mid == "em_123"
    assert capture_send["api_key"] == "re_abc"
    p = capture_send["params"]
    assert p["from"] == "from@x.test"
    assert p["to"] == ["me@x.test"]
    assert p["subject"] == "hi"
    assert p["text"] == "hello"
    assert "html" not in p


def test_empty_body_becomes_placeholder(capture_send):
    msg = Message(to="me@x.test", sender="from@x.test", subject="s", body="")
    ResendBackend().send(msg, api_key="re_abc")
    assert capture_send["params"]["text"] == "(no body)"


def test_html_payload(capture_send):
    msg = Message(to="me@x.test", sender="f@x.test", subject="s", body="<b>hi</b>", html=True)
    ResendBackend().send(msg, api_key="re_abc")
    p = capture_send["params"]
    assert p["html"] == "<b>hi</b>"
    assert "text" not in p


def test_attachment_base64(capture_send, tmp_path):
    f = tmp_path / "note.txt"
    f.write_bytes(b"file-bytes")
    msg = Message(to="me@x.test", sender="f@x.test", subject="s", body="b", attachments=[f])
    ResendBackend().send(msg, api_key="re_abc")
    att = capture_send["params"]["attachments"][0]
    assert att["filename"] == "note.txt"
    assert base64.b64decode(att["content"]) == b"file-bytes"
    assert att["content_type"] == "text/plain"


def test_send_error_is_mapped(monkeypatch):
    def boom(params, options=None):
        raise resend.exceptions.ResendError(
            code=422, error_type="validation_error", message="bad input", suggested_action="fix"
        )

    monkeypatch.setattr(resend.Emails, "send", boom)
    msg = Message(to="me@x.test", sender="f@x.test", subject="s", body="b")
    with pytest.raises(SendError) as exc:
        ResendBackend().send(msg, api_key="re_abc")
    assert "422" in str(exc.value)
    assert "bad input" in str(exc.value)


def test_403_onboarding_hint(monkeypatch):
    def boom(params, options=None):
        raise resend.exceptions.ResendError(
            code=403, error_type="validation_error", message="not allowed", suggested_action="x"
        )

    monkeypatch.setattr(resend.Emails, "send", boom)
    msg = Message(to="other@x.test", sender=ONBOARDING_SENDER, subject="s", body="b")
    with pytest.raises(SendError) as exc:
        ResendBackend().send(msg, api_key="re_abc")
    assert "shared sender" in str(exc.value)


def test_verify_valid_key(monkeypatch):
    monkeypatch.setattr(resend.ApiKeys, "list", lambda params=None: {"data": []})
    assert ResendBackend().verify(api_key="re_abc") is True


def test_verify_invalid_key(monkeypatch):
    def bad(params=None):
        raise resend.exceptions.InvalidApiKeyError(
            message="API key is invalid",
            error_type="invalid_api_key",
            code=401,
        )

    monkeypatch.setattr(resend.ApiKeys, "list", bad)
    assert ResendBackend().verify(api_key="re_bad") is False


def test_verify_scoped_key_still_valid(monkeypatch):
    def restricted(params=None):
        raise resend.exceptions.ResendError(
            code=401,
            error_type="restricted_api_key",
            message="this key can only send",
            suggested_action="use a full key",
        )

    monkeypatch.setattr(resend.ApiKeys, "list", restricted)
    assert ResendBackend().verify(api_key="re_send_only") is True
