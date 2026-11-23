"""Parse ``key=value`` argv tokens into a kwargs dict for the Tushare SDK."""

from __future__ import annotations

from typing import Mapping


def parse_kwargs(tokens: tuple[str, ...] | list[str]) -> dict[str, str]:
    """Convert a sequence of ``key=value`` strings into a dict.

    Values are kept as plain strings — the Tushare SDK handles its own
    type coercion, and list-valued fields (``fields``, ``ts_code`` ...) accept
    comma-separated strings.

    Splitting happens on the *first* ``=`` only, so values containing ``=``
    (e.g. ``url=https://x?y=z``) round-trip safely.

    Raises ``ValueError`` for malformed tokens. The CLI layer converts that
    into a ``click.ClickException``.
    """
    if not tokens:
        return {}

    kwargs: dict[str, str] = {}
    for tok in tokens:
        if "=" not in tok:
            raise ValueError(f"Expected key=value, got: {tok!r}")
        key, _, value = tok.partition("=")
        if not key:
            raise ValueError(f"Empty key in token: {tok!r}")
        kwargs[key] = value

    # Reject duplicate keys so users notice typos early instead of silently
    # letting one win.
    if len(kwargs) != len(tokens):
        seen: set[str] = set()
        duplicates: set[str] = set()
        for k in kwargs:
            if k in seen:
                duplicates.add(k)
            seen.add(k)
        raise ValueError(
            f"Duplicate parameter(s): {sorted(duplicates)}. "
            "Each key=value may appear at most once."
        )

    return kwargs


__all__ = ["parse_kwargs"]
