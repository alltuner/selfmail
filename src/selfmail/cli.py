# ABOUTME: Typer-based CLI — `selfmail [body]` sends by default; init/mcp/doctor subcommands.
# ABOUTME: Bare `selfmail` shows help; a bare first arg is treated as the send body.

from __future__ import annotations

import sys
from importlib.metadata import version
from pathlib import Path
from typing import Annotated

import typer
from typer.main import get_command

from selfmail import config
from selfmail.backends import get_backend
from selfmail.core import send_email
from selfmail.errors import SelfmailError

app = typer.Typer(
    add_completion=False,
    context_settings={"help_option_names": ["-h", "--help"]},
    no_args_is_help=True,
    help='Email yourself from any shell or agent. Shorthand: `selfmail "your message"`.',
)

_COMMANDS = {"send", "init", "mcp", "doctor"}


@app.command()
def send(
    body: Annotated[str | None, typer.Argument(help="message body (or pipe via stdin)")] = None,
    subject: Annotated[str | None, typer.Option("-s", "--subject", help="subject line")] = None,
    attach: Annotated[
        list[Path] | None, typer.Option("-a", "--attach", help="attach a file (repeatable)")
    ] = None,
    html: Annotated[bool, typer.Option("--html", help="send the body as HTML")] = False,
    to: Annotated[str | None, typer.Option("--to", help="override recipient")] = None,
    sender: Annotated[str | None, typer.Option("--from", help="override sender")] = None,
    quiet: Annotated[bool, typer.Option("-q", "--quiet", help="suppress the success line")] = False,
) -> None:
    """Send an email to yourself (the default command)."""
    text = body
    if text is None and not sys.stdin.isatty():
        text = sys.stdin.read().strip()

    message_id, recipient = send_email(
        body=text or "",
        subject=subject,
        to=to,
        sender=sender,
        html=html,
        attachments=attach or [],
    )
    if not quiet:
        typer.echo(f"sent → {recipient} (id {message_id})")


@app.command()
def init(
    force: Annotated[bool, typer.Option("--force", help="reconfigure even if set up")] = False,
    domain: Annotated[
        bool, typer.Option("--domain", help="show domain-verification steps")
    ] = False,
) -> None:
    """Configure: paste a Resend key and get a test email."""
    from selfmail.init_flow import run_init

    raise typer.Exit(run_init(force=force, domain=domain))


@app.command()
def mcp() -> None:
    """Run an MCP server (stdio) exposing a send_email tool."""
    from selfmail.mcp_server import run_mcp

    raise typer.Exit(run_mcp())


@app.command()
def doctor() -> None:
    """Check configuration without sending anything."""
    cfg = config.resolve()
    has_key = bool(cfg.api_key)
    auth_ok = has_key and get_backend().verify(api_key=cfg.api_key)
    typer.echo("backend:   resend")
    typer.echo(f"from:      {cfg.sender or '(unset)'}")
    typer.echo(f"to:        {cfg.to or '(unset)'}")
    typer.echo(f"api key:   {'present' if has_key else 'missing'}")
    typer.echo(f"auth:      {'ok' if auth_ok else 'failed'}")
    typer.echo(f"config:    {config.config_path()}")
    raise typer.Exit(0 if (auth_ok and cfg.to and cfg.sender) else 2)


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)

    if not argv:
        argv = ["--help"]
    elif argv[0] in {"--version", "-V"}:
        typer.echo(f"selfmail {version('selfmail')}")
        return 0
    elif argv[0] not in _COMMANDS and argv[0] not in {"-h", "--help"}:
        # `selfmail "hi"` / `selfmail -s x "hi"` default to the send command.
        argv = ["send", *argv]

    command = get_command(app)
    try:
        command(argv)
    except SelfmailError as exc:
        typer.echo(f"selfmail: {exc}", err=True)
        return exc.exit_code
    except SystemExit as exc:
        return int(exc.code) if isinstance(exc.code, int) else 0
    return 0
