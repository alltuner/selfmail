# ABOUTME: Tests for the MCP server — the missing-extra guard and tool registration.
# ABOUTME: Uses the mcp dev dependency for the happy path; mocks the resend boundary.

import anyio
import resend

from selfmail import mcp_server


def test_run_mcp_without_extra(monkeypatch, capsys):
    def no_mcp():
        raise ImportError("no mcp")

    monkeypatch.setattr(mcp_server, "_load_fastmcp", no_mcp)
    assert mcp_server.run_mcp() == 2
    assert "selfmail[mcp]" in capsys.readouterr().err


def test_send_email_tool_registered():
    server = mcp_server.build_server()
    tools = anyio.run(server.list_tools)
    assert "send_email" in [t.name for t in tools]


def test_send_email_tool_sends(monkeypatch):
    monkeypatch.setenv("RESEND_API_KEY", "re_x")
    monkeypatch.setenv("SELFMAIL_TO", "me@x.test")
    monkeypatch.setenv("SELFMAIL_FROM", "me@x.test")
    captured = {}

    def _send(params, options=None):
        captured["params"] = params
        return {"id": "em_mcp"}

    monkeypatch.setattr(resend.Emails, "send", _send)

    server = mcp_server.build_server()
    result = anyio.run(server.call_tool, "send_email", {"subject": "s", "body": "b"})
    assert captured["params"]["subject"] == "s"
    assert "em_mcp" in repr(result)
