---
title: MCP tool
description: The arguments and the result of the send_email tool of the selfmail MCP server.
sidebar:
  order: 3
---

`selfmail mcp` runs an MCP server named `selfmail` over stdio. It offers one tool.

## send_email

Send an email to yourself: the configured recipient, or the address in `to`.

| Argument | Type | Required | Description |
|---|---|---|---|
| `subject` | string | yes | The subject line. |
| `body` | string | yes | The message body. |
| `to` | string | no | Send to this address, not to the configured recipient. |
| `html` | boolean | no | Send the body as HTML. The default is `false`. |

The tool returns an object with the message ID from Resend and the recipient:

```json
{
  "id": "49a3999c-0ce1-4ea6-ab68-afcd6dc2e794",
  "to": "you@example.com"
}
```

The tool uses the same configuration as the command: the config file and the environment variables. See [Environment variables](/docs/reference/environment-variables/). It has no argument for the sender or for attachments.

When the configuration is incomplete or Resend refuses the message, the tool call fails and the error message says why. For example: `no Resend API key — run selfmail init (or set RESEND_API_KEY)`.

To add the server to an agent, see [Use selfmail with coding agents](/docs/guides/mcp-server/).
