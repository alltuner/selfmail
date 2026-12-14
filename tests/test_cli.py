# ABOUTME: Tests for CLI dispatch — send, stdin, missing config, version, quiet.
# ABOUTME: Mocks the resend SDK boundary; exercises real arg parsing and exit codes.

import io
from importlib.metadata import version

import pytest
import resend

from selfmail import cli


@pytest.fixture
def fake_send(monkeypatch):
    captured = {}

    def _send(params, options=None):
        captured["params"] = params
        return {"id": "em_cli"}

    monkeypatch.setattr(resend.Emails, "send", _send)
    return captured


@pytest.fixture
def configured(monkeypatch):
    monkeypatch.setenv("RESEND_API_KEY", "re_x")
    monkeypatch.setenv("SELFMAIL_TO", "me@x.test")
    monkeypatch.setenv("SELFMAIL_FROM", "me@x.test")


def test_send_success(fake_send, configured, capsys):
    rc = cli.main(["hello", "-s", "subj"])
    assert rc == 0
    assert fake_send["params"]["subject"] == "subj"
    assert fake_send["params"]["text"] == "hello"
    assert "sent → me@x.test (id em_cli)" in capsys.readouterr().out


def test_send_from_stdin(fake_send, configured, monkeypatch):
    monkeypatch.setattr("sys.stdin", io.StringIO("piped body"))
    rc = cli.main(["-s", "s"])
    assert rc == 0
    assert fake_send["params"]["text"] == "piped body"


def test_quiet_suppresses_output(fake_send, configured, capsys):
    cli.main(["hi", "-q"])
    assert capsys.readouterr().out == ""


def test_missing_key_is_config_error(capsys):
    rc = cli.main(["hi"])
    assert rc == 2
    assert "init" in capsys.readouterr().err


def test_missing_sender_is_config_error(monkeypatch, capsys):
    monkeypatch.setenv("RESEND_API_KEY", "re_x")
    monkeypatch.setenv("SELFMAIL_TO", "me@x.test")
    # No SELFMAIL_FROM and no config file → sender must not silently default.
    rc = cli.main(["hi"])
    assert rc == 2
    assert "sender" in capsys.readouterr().err


def test_version(capsys):
    rc = cli.main(["--version"])
    assert rc == 0
    assert capsys.readouterr().out.strip() == f"selfmail {version('selfmail')}"


@pytest.mark.parametrize("argv", [["-h"], ["send", "-h"], ["doctor", "-h"]])
def test_short_help_flag(argv, capsys):
    rc = cli.main(argv)
    assert rc == 0
    assert "Usage:" in capsys.readouterr().out


def test_default_subject_used(fake_send, configured):
    cli.main(["body-only"])
    assert fake_send["params"]["subject"].startswith("selfmail ")


def test_multiple_attachments(fake_send, configured, tmp_path):
    a = tmp_path / "a.txt"
    a.write_bytes(b"aaa")
    b = tmp_path / "b.txt"
    b.write_bytes(b"bbb")
    rc = cli.main(["see files", "-a", str(a), "-a", str(b)])
    assert rc == 0
    names = [att["filename"] for att in fake_send["params"]["attachments"]]
    assert names == ["a.txt", "b.txt"]


def test_no_args_shows_help(capsys):
    rc = cli.main([])
    out = capsys.readouterr().out
    assert rc == 0
    assert "Usage" in out or "Commands" in out
