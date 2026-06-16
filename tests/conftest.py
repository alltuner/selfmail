# ABOUTME: Shared pytest fixtures — isolate config and environment per test.
# ABOUTME: Points SELFMAIL_CONFIG at a tmp file and clears selfmail env vars.

import pytest


@pytest.fixture(autouse=True)
def isolated_env(tmp_path, monkeypatch):
    for var in ("RESEND_API_KEY", "SELFMAIL_TO", "SELFMAIL_FROM", "XDG_CONFIG_HOME"):
        monkeypatch.delenv(var, raising=False)
    monkeypatch.setenv("SELFMAIL_CONFIG", str(tmp_path / "config.toml"))
    yield
