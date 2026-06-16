# ABOUTME: Typed exceptions for selfmail with their process exit codes.
# ABOUTME: ConfigError → 2 (config/usage), SendError → 1 (delivery failed).


class SelfmailError(Exception):
    """Base error; carries the process exit code to return from the CLI."""

    exit_code: int = 1


class ConfigError(SelfmailError):
    """Missing or invalid configuration, or a usage error."""

    exit_code = 2


class SendError(SelfmailError):
    """The backend rejected the message or the network failed."""

    exit_code = 1
