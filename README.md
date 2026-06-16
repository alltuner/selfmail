# selfmail

**Email yourself from any shell or AI agent — one tiny command, over [Resend](https://resend.com).**

```bash
uvx selfmail "the build is green"
```

`selfmail` sends an email to a pre-configured "me" address with no ceremony. It runs
anywhere — your laptop, a cron job, a cloud runner, or an AI agent — with no GUI and no
local mail server. After a one-time `selfmail init`, sending is a single command.

## Get started

```bash
uvx selfmail init          # paste a Resend API key once; it sends you a test email
uvx selfmail "done"        # send yourself a note
```

`init` deep-links you straight to the Resend create-key page, captures the key without
echoing it, and proves the whole pipeline by emailing you on the spot — no DNS setup
needed (Resend's shared sender delivers to your own address).

## Sending

```bash
selfmail -s "build finished" "all green on main"   # subject + body
echo "$(tail -50 build.log)" | selfmail -s "log"    # body from stdin
selfmail -s "the report" -a report.html "attached"  # attachment
selfmail --html "<h1>hi</h1>"                       # HTML body
```

| Flag | Meaning |
|---|---|
| `-s, --subject` | Subject (default: a timestamp) |
| `-a, --attach` | Attach a file (repeatable) |
| `--html` | Send the body as HTML |
| `--to` / `--from` | Override recipient / sender |
| `-q, --quiet` | Suppress the success line |

## Configuration

Resolution order: **flag → environment → config file → default**.

The config file lives at `~/.config/selfmail/config.toml` (mode `600`), written by
`selfmail init`. For CI or cloud boxes, skip the file and set environment variables:

```bash
export RESEND_API_KEY=re_...
export SELFMAIL_TO=you@example.com
export SELFMAIL_FROM=onboarding@resend.dev   # or agent@yourdomain.com once verified
```

Run `selfmail doctor` to check what's configured without sending anything.

## For agents

`selfmail mcp` runs an MCP server (stdio) exposing a single `send_email` tool:

```bash
uvx --from 'selfmail[mcp]' selfmail mcp
```

## License

[MIT](LICENSE)
