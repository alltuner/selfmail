---
title: Environment variables and config file
description: Every setting selfmail reads, where it reads it from, and which source wins.
sidebar:
  order: 2
---

## Environment variables

| Variable | Sets |
|---|---|
| `RESEND_API_KEY` | The Resend API key. |
| `SELFMAIL_TO` | The recipient. |
| `SELFMAIL_FROM` | The sender. Required: there is no default. |
| `SELFMAIL_CONFIG` | The path of the config file. |

`SELFMAIL_CONFIG` replaces the default path (`~/.config/selfmail/config.toml`, or `$XDG_CONFIG_HOME/selfmail/config.toml`).

## Config file

The file is TOML. `selfmail init` writes it with mode 0600.

| Key | Sets |
|---|---|
| `to` | The recipient. |
| `from` | The sender. |
| `resend.api_key` | The Resend API key. |

```toml title="~/.config/selfmail/config.toml"
to   = "you@example.com"
from = "onboarding@resend.dev"

[resend]
api_key = "re_xxx"
```

## Order of precedence

For each value, selfmail uses the first source that has it:

| Value | 1 | 2 | 3 |
|---|---|---|---|
| Recipient | `--to` | `SELFMAIL_TO` | `to` in the file |
| Sender | `--from` | `SELFMAIL_FROM` | `from` in the file |
| API key | | `RESEND_API_KEY` | `resend.api_key` in the file |

The API key has no command-line flag. The MCP tool accepts a `to` argument, and has no argument for the sender.
