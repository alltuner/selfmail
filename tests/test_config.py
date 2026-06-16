# ABOUTME: Tests for config resolution precedence and chmod-600 persistence.
# ABOUTME: flag > env > file > default, plus the save() permission guarantee.

import stat

from selfmail import config


def test_nothing_set_has_no_sender_default():
    # The shared onboarding sender must NOT be a silent default.
    cfg = config.resolve()
    assert cfg.api_key is None
    assert cfg.to is None
    assert cfg.sender is None


def test_env_values(monkeypatch):
    monkeypatch.setenv("RESEND_API_KEY", "re_env")
    monkeypatch.setenv("SELFMAIL_TO", "me@env.test")
    monkeypatch.setenv("SELFMAIL_FROM", "from@env.test")
    cfg = config.resolve()
    assert cfg.api_key == "re_env"
    assert cfg.to == "me@env.test"
    assert cfg.sender == "from@env.test"


def test_file_values():
    config.save(api_key="re_file", to="me@file.test", sender="from@file.test")
    cfg = config.resolve()
    assert cfg.api_key == "re_file"
    assert cfg.to == "me@file.test"
    assert cfg.sender == "from@file.test"


def test_precedence_flag_over_env_over_file(monkeypatch):
    config.save(api_key="re_file", to="file@x.test", sender="file_from@x.test")
    monkeypatch.setenv("SELFMAIL_TO", "env@x.test")

    # flag beats env beats file
    assert config.resolve(to="flag@x.test").to == "flag@x.test"
    # env beats file
    assert config.resolve().to == "env@x.test"
    # file is the fallback for the key (no flag/env)
    assert config.resolve().api_key == "re_file"


def test_save_is_chmod_600():
    path = config.save(api_key="re_secret", to="me@x.test", sender=config.ONBOARDING_SENDER)
    mode = stat.S_IMODE(path.stat().st_mode)
    assert mode == 0o600


def test_config_path_override(monkeypatch, tmp_path):
    custom = tmp_path / "nested" / "cfg.toml"
    monkeypatch.setenv("SELFMAIL_CONFIG", str(custom))
    assert config.config_path() == custom
