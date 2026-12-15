# ABOUTME: The `selfmail mcp` stdio server exposing a single send_email tool.
# ABOUTME: The mcp dependency is optional; this module imports it lazily.

from __future__ import annotations

import sys
from importlib.metadata import version

from selfmail import core


def _load_mcp_server():
    from mcp.server.mcpserver import MCPServer

    return MCPServer


def build_server():
    """Construct the MCP server with the send_email tool registered."""
    mcp_server_class = _load_mcp_server()
    server = mcp_server_class("selfmail", version=version("selfmail"))

    @server.tool()
    def send_email(
        subject: str,
        body: str,
        to: str | None = None,
        html: bool = False,
    ) -> dict:
        """Send an email to yourself (the configured recipient, or `to`)."""
        message_id, recipient = core.send_email(subject=subject, body=body, to=to, html=html)
        return {"id": message_id, "to": recipient}

    return server


def run_mcp() -> int:
    try:
        server = build_server()
    except ModuleNotFoundError as error:
        if error.name != "mcp":
            raise
        print("MCP support needs the extra: install `selfmail[mcp]`.", file=sys.stderr)
        return 2
    server.run()
    return 0
