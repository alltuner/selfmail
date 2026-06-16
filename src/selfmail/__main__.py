# ABOUTME: Enables `python -m selfmail` by delegating to the CLI entry point.
# ABOUTME: Mirrors the `selfmail` console script.

import sys

from selfmail.cli import main

if __name__ == "__main__":
    sys.exit(main())
