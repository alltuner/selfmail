# ABOUTME: Argument parsing and command dispatch for the selfmail CLI.
# ABOUTME: Default command sends; subcommands are init, mcp, and doctor.

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from selfmail import __version__, config
from selfmail.backends import get_backend
from selfmail.core import send_email
from selfmail.errors import SelfmailError

_SUBCOMMANDS = {"init", "mcp", "doctor"}


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if "--version" in argv:
        print(f"selfmail {__version__}")
        return 0
    try:
        if argv and argv[0] in _SUBCOMMANDS:
            return _dispatch(argv[0], argv[1:])
        return _send(argv)
    except SelfmailError as exc:
        print(f"selfmail: {exc}", file=sys.stderr)
        return exc.exit_code


def _dispatch(command: str, rest: list[str]) -> int:
    if command == "init":
        from selfmail.init_flow import run_init

        p = argparse.ArgumentParser(prog="selfmail init")
        p.add_argument("--force", action="store_true", help="reconfigure even if already set up")
        p.add_argument("--domain", action="store_true", help="also show domain-verification steps")
        args = p.parse_args(rest)
        return run_init(force=args.force, domain=args.domain)
    if command == "mcp":
        from selfmail.mcp_server import run_mcp

        return run_mcp()
    if command == "doctor":
        return _doctor()
    raise AssertionError(command)  # unreachable


def _send(argv: list[str]) -> int:
    p = argparse.ArgumentParser(
        prog="selfmail",
        description="Email yourself from any shell.",
        epilog=(
            "commands:\n"
            "  selfmail [body]     send an email (this is the default)\n"
            "  selfmail init       configure: paste a Resend key, get a test email\n"
            "  selfmail doctor     check configuration without sending\n"
            "  selfmail mcp        run an MCP server exposing a send_email tool\n"
            "  selfmail --version  print the version\n\n"
            "Run `selfmail <command> --help` for a command's options."
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    p.add_argument("body", nargs="?", help="message body (or pipe it via stdin)")
    p.add_argument("-s", "--subject", help="subject line (default: a timestamp)")
    p.add_argument(
        "-a",
        "--attach",
        action="append",
        type=Path,
        default=[],
        metavar="FILE",
        help="attach a file (repeatable)",
    )
    p.add_argument("--html", action="store_true", help="send the body as HTML")
    p.add_argument("--to", help="override recipient")
    p.add_argument("--from", dest="sender", help="override sender")
    p.add_argument("-q", "--quiet", action="store_true", help="suppress the success line")
    args = p.parse_args(argv)

    body = args.body
    if body is None and not sys.stdin.isatty():
        body = sys.stdin.read().strip()

    message_id, recipient = send_email(
        body=body or "",
        subject=args.subject,
        to=args.to,
        sender=args.sender,
        html=args.html,
        attachments=args.attach,
    )
    if not args.quiet:
        print(f"sent → {recipient} (id {message_id})")
    return 0


def _doctor() -> int:
    cfg = config.resolve()
    has_key = bool(cfg.api_key)
    auth_ok = has_key and get_backend().verify(api_key=cfg.api_key)
    print("backend:   resend")
    print(f"from:      {cfg.sender or '(unset)'}")
    print(f"to:        {cfg.to or '(unset)'}")
    print(f"api key:   {'present' if has_key else 'missing'}")
    print(f"auth:      {'ok' if auth_ok else 'failed'}")
    print(f"config:    {config.config_path()}")
    usable = bool(auth_ok and cfg.to and cfg.sender)
    return 0 if usable else 2
