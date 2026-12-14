---
title: CLI reference
description: Every selfmail command, option and exit code.
sidebar:
  order: 1
---

| Command | What it does |
|---|---|
| `selfmail [BODY]` | Send an email. This is the default command. |
| `selfmail send` | The same, by its name. |
| `selfmail init` | Set up selfmail. |
| `selfmail doctor` | Check the configuration. |
| `selfmail mcp` | Run the MCP server. |
| `selfmail --version` | Print the version. |

Run `selfmail <command> --help` (or `-h`) for the options of a command. When the first argument is not a command name, selfmail runs `send`. `selfmail` with no arguments prints the help.

## send

```text
selfmail [-s SUBJECT] [-a FILE]... [--html]
         [--to ADDRESS] [--from ADDRESS] [-q] [BODY]
```

| Argument or option | Description |
|---|---|
| `BODY` | The message body. When you omit it and stdin is not a terminal, selfmail reads the body from stdin. When there is no body at all, the body is `(no body)`. |
| `-s`, `--subject` | The subject line, as text. The default is `selfmail ` followed by the local date and time, as in `selfmail 2026-12-14 14:05`. |
| `-a`, `--attach` | Attach the file at this path. Repeat the option for more files. |
| `--html` | Send the body as HTML, not as plain text. |
| `--to` | Send to this address, not to the configured recipient. |
| `--from` | Send from this address, not from the configured sender. |
| `-q`, `--quiet` | Do not print the success line. |

On success, `send` prints this line to stdout:

```text
sent → you@example.com (id 49a3999c-0ce1-4ea6-ab68-afcd6dc2e794)
```

`send` needs an API key, a recipient and a sender. When one is missing, it exits with code 2 and names the missing value. See [Environment variables](/docs/reference/environment-variables/).

## init

```text
selfmail init [--force] [--domain]
```

| Option | Description |
|---|---|
| `--force` | Set up again, even when a working configuration exists. |
| `--domain` | Print the steps to send from your own domain, after the setup. |

`init` asks for your email address and a Resend API key, sends a test email from `onboarding@resend.dev` to prove the key works, asks for the sender address, and writes the config file. It accepts a wrong key up to three times. It saves nothing until a test email has been sent.

## doctor

```text
selfmail doctor
```

`doctor` takes no options. It prints the backend, the sender, the recipient, whether an API key is present, whether the key authenticates, and the path of the config file. It sends no email and never prints the key.

```text
backend:   resend
from:      onboarding@resend.dev
to:        you@example.com
api key:   present
auth:      ok
config:    /Users/you/.config/selfmail/config.toml
```

An unset value shows as `(unset)`. `doctor` exits with code 0 when the key authenticates and both addresses are set. Otherwise it exits with code 2.

## mcp

```text
selfmail mcp
```

`mcp` runs the MCP server over stdio. It needs the `mcp` extra (`selfmail[mcp]`). Without it, `mcp` exits with code 2. See [MCP tool](/docs/reference/mcp-tool/).

## version

`selfmail --version` (or `-V`) prints the version, as in `selfmail 0.1.x`. The option works only as the first argument.

## Exit codes

| Code | Meaning |
|---|---|
| 0 | Success. |
| 1 | The send failed: a network error, or Resend rejected the message. |
| 2 | A configuration or usage error: a missing key, recipient or sender, an unknown option, a missing attachment, a failed `doctor` check, or a missing `mcp` extra. |

When selfmail fails, it prints `selfmail: <reason>` to stderr.
