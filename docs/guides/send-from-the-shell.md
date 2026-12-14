---
title: Send email from the shell
description: Send a note, a command's output or a file from a terminal, a script or a cron job.
sidebar:
  order: 1
---

Run `selfmail` with the message body as its first argument. selfmail sends the email to the recipient you set up with `selfmail init`.

```sh
selfmail "the build is green"
```

## Add a subject

Without `-s`, the subject is a timestamp such as `selfmail 2026-12-14 14:05`, in your local time.

```sh
selfmail -s "build finished" "all green on main"
```

## Send a command's output

When you give no body and the input is a pipe, selfmail reads the body from stdin. It removes the whitespace at the start and end.

```sh
tail -50 build.log | selfmail -s "log tail"
some-command 2>&1 | selfmail -s "cron output"
```

:::note[An argument wins over a pipe]
When you give a body as an argument, selfmail ignores stdin. When you give no body and nothing is piped in, the body is `(no body)`.
:::

## Attach files

Use `-a` once for each file. The attachment keeps the file's name, and selfmail guesses its content type from the name.

```sh
selfmail -s "the report" -a report.html -a chart.png "see attached"
```

If a file does not exist, selfmail exits with code 2 and sends nothing.

## Send HTML

With `--html`, selfmail sends the body as the HTML part of the email, with no plain text part.

```sh
selfmail --html "<h1>Shipped</h1><p>v1.2 is live.</p>"
```

## Send to another address or from another sender

`--to` and `--from` change the recipient or the sender for one email. A sender other than `onboarding@resend.dev` must belong to a domain you verified in Resend. See [Configure the key, recipient and sender](/docs/guides/configuration/).

```sh
selfmail --to ops@example.com "heads up"
```

## Use it in scripts

On success, selfmail prints `sent → <recipient> (id <message-id>)` and exits with code 0. Add `-q` to print nothing.

```sh
selfmail -q "silent ping"
```

The exit code tells a script what went wrong: 1 when the send failed, 2 for a configuration or usage error. See [CLI reference](/docs/reference/cli/#exit-codes).

```sh
make test && selfmail -q "tests passed" || selfmail -q "tests failed"
```
