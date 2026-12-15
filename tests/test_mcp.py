# ABOUTME: Tests for the MCP server — the missing-extra guard and tool registration.
# ABOUTME: Uses the mcp dev dependency for the happy path; mocks the resend boundary.

import json
from importlib.metadata import version

import anyio
import pytest
import resend

from selfmail import mcp_server


def test_run_mcp_without_extra(monkeypatch, capsys):
    def no_mcp():
        raise ModuleNotFoundError("No module named 'mcp'", name="mcp")

    monkeypatch.setattr(mcp_server, "_load_mcp_server", no_mcp)
    assert mcp_server.run_mcp() == 2
    assert "selfmail[mcp]" in capsys.readouterr().err


def test_run_mcp_shows_other_import_errors(monkeypatch):
    def incompatible_mcp():
        raise ModuleNotFoundError("No module named 'mcp.server.fastmcp'", name="mcp.server.fastmcp")

    monkeypatch.setattr(mcp_server, "_load_mcp_server", incompatible_mcp)
    with pytest.raises(ModuleNotFoundError, match="mcp.server.fastmcp"):
        mcp_server.run_mcp()


def test_server_reports_the_selfmail_version():
    assert mcp_server.build_server().version == version("selfmail")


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
    assert not result.is_error
    payloads = [json.loads(block.text) for block in result.content]
    assert payloads == [{"id": "em_mcp", "to": "me@x.test"}]


def test_send_email_tool_schema():
    server = mcp_server.build_server()
    (tool,) = anyio.run(server.list_tools)
    assert tool.name == "send_email"
    assert tool.description == "Send an email to yourself (the configured recipient, or `to`)."
    properties = tool.input_schema["properties"]
    assert properties["subject"]["type"] == "string"
    assert properties["body"]["type"] == "string"
    assert properties["to"]["anyOf"] == [{"type": "string"}, {"type": "null"}]
    assert properties["to"]["default"] is None
    assert properties["html"]["type"] == "boolean"
    assert properties["html"]["default"] is False
    assert tool.input_schema["required"] == ["subject", "body"]
