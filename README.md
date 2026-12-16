<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://brand.alltuner.com/logos/selfmail/carved/horizontal-on-dark-plate.svg">
    <img src="https://brand.alltuner.com/logos/selfmail/carved/horizontal.svg" alt="selfmail">
  </picture>
</p>

selfmail emails you from a shell or an AI agent with one command, over [Resend](https://resend.com). After a one-time `selfmail init`, `selfmail "done"` sends a note to your own address. It needs no mail server and no GUI, so it runs on a laptop, in a cron job, in CI or in an agent sandbox. It is for people who want a message when a long task ends, and for agents that need to report back. It also ships an MCP server with a `send_email` tool.

## Install

```sh
uv tool install selfmail
```

Or run it once without installing: `uvx selfmail "hello"`. It needs Python 3.11 or newer.

## Example

```sh
selfmail init
selfmail -s "build finished" "all green on main"
```

## Learn more

- [selfmail.alltuner.com](https://selfmail.alltuner.com/): the project site.
- [Getting started](https://selfmail.alltuner.com/docs/getting-started/): install it, connect it to Resend and send your first email.
- [Send email from the shell](https://selfmail.alltuner.com/docs/guides/send-from-the-shell/): subjects, pipes, attachments and HTML.
- [Use selfmail with coding agents](https://selfmail.alltuner.com/docs/guides/mcp-server/): the MCP server and the agent skill.
- [CLI reference](https://selfmail.alltuner.com/docs/reference/cli/): every command, option and exit code.
- [Changelog](https://selfmail.alltuner.com/docs/changelog/)
- [Contributing](CONTRIBUTING.md)
- [License](https://github.com/alltuner/selfmail/blob/main/LICENSE): MIT.
- [Sponsor the project](https://alltuner.com/sponsor/)

selfmail is an open source project by [All Tuner Labs](https://www.alltuner.com/).
