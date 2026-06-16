# ABOUTME: Tests for the guided init flow — persist on success, re-prompt on failure.
# ABOUTME: Fakes getpass/input and the resend send boundary; never hits the network.

import stat

import pytest
import resend
import resend.exceptions

from selfmail import config, init_flow


def _answers(monkeypatch, keys, email="me@x.test", sender=""):
    """Feed a queue of pasted keys, an email answer, and a sender answer.

    `sender=""` accepts the default (the onboarding sender) at the sender prompt.
    """
    queue = list(keys)
    monkeypatch.setattr(init_flow, "getpass", lambda prompt="": queue.pop(0))

    def fake_input(prompt=""):
        return email if "email" in prompt.lower() else sender

    monkeypatch.setattr("builtins.input", fake_input)


def test_init_persists_on_success(monkeypatch, capsys):
    _answers(monkeypatch, ["re_good"])
    monkeypatch.setattr(resend.Emails, "send", lambda params, options=None: {"id": "em_1"})

    rc = init_flow.run_init()
    assert rc == 0

    cfg = config.resolve()
    assert cfg.api_key == "re_good"
    assert cfg.to == "me@x.test"
    assert cfg.sender == config.ONBOARDING_SENDER  # accepted the default at the prompt
    assert stat.S_IMODE(config.config_path().stat().st_mode) == 0o600
    assert "inbox" in capsys.readouterr().out.lower()


def test_init_reprompts_then_succeeds(monkeypatch):
    _answers(monkeypatch, ["re_bad", "re_good"])
    calls = {"n": 0}

    def send(params, options=None):
        calls["n"] += 1
        if calls["n"] == 1:
            raise resend.exceptions.ResendError(
                code=401, error_type="invalid_api_key", message="nope", suggested_action="x"
            )
        return {"id": "em_ok"}

    monkeypatch.setattr(resend.Emails, "send", send)
    assert init_flow.run_init() == 0
    assert config.resolve().api_key == "re_good"


def test_init_gives_up_after_failures(monkeypatch):
    _answers(monkeypatch, ["re_1", "re_2", "re_3"])

    def always_fail(params, options=None):
        raise resend.exceptions.ResendError(
            code=401, error_type="invalid_api_key", message="nope", suggested_action="x"
        )

    monkeypatch.setattr(resend.Emails, "send", always_fail)
    from selfmail.errors import ConfigError

    with pytest.raises(ConfigError):
        init_flow.run_init()
    # nothing persisted
    assert config.resolve().api_key is None
