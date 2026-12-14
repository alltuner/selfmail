---
install:
  - label: uv
    command: uv tool install selfmail
  - label: From source
    command: git clone https://github.com/alltuner/selfmail.git && cd selfmail && uv sync
install_note: Or run it once without installing, with `uvx selfmail "hello"`.
usage:
  lang: sh
  code: |
    selfmail -s "build finished" "all green on main"
  caption: Send yourself an email with a subject and a body.
demo:
  - label: Send
    terminal: |
      # Set up once: paste a Resend key, get a test email
      $ selfmail init
      # Then send from anywhere
      $ selfmail -s "build finished" "all green on main"
      sent → you@example.com (id 49a3999c-0ce1-4ea6-ab68-afcd6dc2e794)
      # Pipe a command's output into the body
      $ make test 2>&1 | selfmail -s "test run"
      sent → you@example.com (id 8b1fd5e0-6c2a-4d7e-9f13-0a5c7d2e4b96)
    caption: One setup step, then one command per email.
  - label: Check
    terminal: |
      $ selfmail doctor
      backend:   resend
      from:      onboarding@resend.dev
      to:        you@example.com
      api key:   present
      auth:      ok
      config:    /Users/you/.config/selfmail/config.toml
    caption: "`selfmail doctor` checks your setup without sending."
facts:
  - MIT license
  - Python 3.11 or newer
  - Sends through Resend
  - No mail server needed
features:
  - title: One command
    body: "`selfmail \"done\"` sends the email. Give the body as an argument, or pipe it in on stdin."
  - title: It runs where you work
    body: Your laptop, a cron job, a CI runner or an agent sandbox. Set three environment variables and skip the config file.
  - title: Setup that proves itself
    body: "`selfmail init` sends you a real test email before it saves anything. The shared sender needs no DNS setup."
  - title: Attachments and HTML
    body: Attach files with `-a`, as many as you need. Add `--html` to send the body as HTML.
  - title: An MCP server for agents
    body: "`selfmail mcp` gives an agent a `send_email` tool, with the same configuration as the command."
  - title: Your key stays private
    body: "`init` reads the key without echo and writes the config file with mode 0600."
steps:
  - title: Install it
    body: Install selfmail as a tool with uv. It needs Python 3.11 or newer.
    code: |
      uv tool install selfmail
    lang: sh
  - title: Set it up once
    body: "`init` opens the Resend page where you create an API key. Paste the key, give your email address, and check your inbox."
    code: |
      selfmail init
    lang: sh
  - title: Send yourself a note
    body: The first argument is the body. Add `-s` for a subject.
    code: |
      selfmail -s "build finished" "all green on main"
    lang: sh
agent:
  title: Your agent can tell you when it is done.
  body: A long task ends, and you are not at your desk. Give your agent the `send_email` tool through the MCP server, or let it run the command. It needs only `RESEND_API_KEY`, `SELFMAIL_TO` and `SELFMAIL_FROM` in its environment.
  prompt: |
    When a long task finishes, or when you need my input, email me with
    `selfmail -s "<short subject>" "<what happened and what you need>"`.
faq:
  - q: Do I need my own domain?
    a: No. The shared sender `onboarding@resend.dev` needs no DNS setup. It delivers only to the email address of your Resend account, which is all you need to email yourself.
  - q: Can I email other people?
    a: Yes. Verify a domain in Resend, then set the sender to an address on it. Pass `--to` to send to another recipient.
  - q: Which email services does it support?
    a: Resend only.
  - q: Where does it keep my API key?
    a: In `~/.config/selfmail/config.toml`, with mode 0600, or in the `RESEND_API_KEY` environment variable. A variable takes priority over the file.
---
