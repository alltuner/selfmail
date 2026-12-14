---
title: Configure the key, recipient and sender
description: Set the Resend key, the recipient and the sender with the config file or with environment variables, and send from your own domain.
sidebar:
  order: 3
---

selfmail needs three values: a Resend API key, a recipient (`to`) and a sender (`from`). `selfmail init` collects them and writes them to a file. You can also set each one by environment variable or by flag.

selfmail uses the first value it finds in this order:

1. The command-line flag (`--to`, `--from`).
2. The environment variable.
3. The config file.

There is no built-in default for any value. In particular, selfmail never picks a sender for you: `init` asks for one.

## Set up with `selfmail init`

```sh
selfmail init
```

`init` opens the Resend page for a new API key, asks for your email address, checks the key with a test email, asks for the sender, and saves the file. If selfmail is already set up and the key works, `init` says so and stops. Add `--force` to set it up again.

Create the key with Sending access, the least access that selfmail needs.

## The config file

`init` writes `~/.config/selfmail/config.toml`, or `$XDG_CONFIG_HOME/selfmail/config.toml` when that variable is set. The file has mode 0600.

```toml title="~/.config/selfmail/config.toml"
to   = "you@example.com"
from = "onboarding@resend.dev"

[resend]
api_key = "re_xxx"
```

Set `SELFMAIL_CONFIG` to use a file at another path.

## Use environment variables in CI and cron

On a machine with no config file, set the three variables:

```sh
export RESEND_API_KEY=re_xxx
export SELFMAIL_TO=you@example.com
export SELFMAIL_FROM=onboarding@resend.dev
selfmail "from CI"
```

In CI, store the key as a secret of your CI service. See [Environment variables](/docs/reference/environment-variables/) for the full list.

## Check the configuration

`selfmail doctor` prints the values selfmail resolved, checks that the key authenticates, and sends nothing. It never prints the key. It exits with code 0 when the setup works and 2 when it does not.

```console
$ selfmail doctor
backend:   resend
from:      onboarding@resend.dev
to:        you@example.com
api key:   present
auth:      ok
config:    /Users/you/.config/selfmail/config.toml
```

## Send to anyone, from your own domain

Resend's shared sender, `onboarding@resend.dev`, delivers only to the email address of your Resend account. That is enough to email yourself. When Resend refuses a message from the shared sender, selfmail adds a note that tells you so.

To send from your own address, or to other people:

1. Verify a domain in Resend. `selfmail init --domain` prints the steps. If your DNS is on Cloudflare, Resend can create the MX, SPF and DKIM records for you.
2. Set the sender to an address on that domain, with `SELFMAIL_FROM`, `--from`, or `selfmail init --force`.
3. Set a different recipient with `SELFMAIL_TO` or `--to` when you need one.
