"""Tushare API token configuration."""

from __future__ import annotations

import os

import click


def get_token() -> str:
    """Read the Tushare Pro API token from the ``TUSHARE_TOKEN`` env var.

    Returns the token string, or raises :class:`click.ClickException` with a
    user-friendly setup hint if the variable is missing or empty.
    """
    token = os.environ.get("TUSHARE_TOKEN")
    if not token:
        raise click.ClickException(
            "TUSHARE_TOKEN environment variable is not set.\n"
            "Get a token from https://tushare.pro and run:\n"
            "  export TUSHARE_TOKEN=your_token_here"
        )
    return token
