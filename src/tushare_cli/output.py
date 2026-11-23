"""Render a Tushare result DataFrame as a table or JSON string."""

from __future__ import annotations

import pandas as pd
from tabulate import tabulate


def render(
    df: pd.DataFrame,
    *,
    as_json: bool = False,
    head: int | None = None,
) -> str:
    """Return a printable string for the given DataFrame.

    - Empty DataFrame → ``"(no data)\\n"``.
    - ``as_json=True`` → pretty-printed JSON array of records.
    - Otherwise → a ``psql``-style table (compact, fits narrow terminals).
    - ``head`` truncates to the first N rows *before* rendering.
    """
    if df is None or len(df) == 0:
        return "(no data)\n"

    if head is not None:
        if head < 0:
            raise ValueError(f"--head must be non-negative, got {head}")
        df = df.head(head)

    if as_json:
        return df.to_json(orient="records", force_ascii=False, indent=2) + "\n"

    return (
        tabulate(
            df,
            headers="keys",
            tablefmt="psql",
            showindex=False,
            disable_numparse=True,
        )
        + "\n"
    )


__all__ = ["render"]
