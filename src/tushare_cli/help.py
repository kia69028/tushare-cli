"""Per-API help: load and render the bundled help JSON files.

Each Tushare API we know about has a JSON file under
``tushare_cli/data/help/{name}.json`` (built from tushare-docs/ by the helper
script). :func:`load_help` reads one, :func:`render_help` formats it as a
terminal-friendly multi-section block.
"""

from __future__ import annotations

import json
from importlib.resources import files
from typing import Any, Mapping

import pandas as pd
from tabulate import tabulate


def load_help(name: str) -> Mapping[str, Any] | None:
    """Return the help dict for ``name`` or ``None`` if no file exists.

    The lookup uses :mod:`importlib.resources` so the data ships with both
    editable installs and wheel installs (the latter requires the json files
    to be declared as artifacts in ``pyproject.toml``).
    """
    resource = files("tushare_cli.data.help").joinpath(f"{name}.json")
    if not resource.exists():
        return None
    import json

    with resource.open("r", encoding="utf-8") as fh:
        return json.load(fh)


def _table(rows: list[dict[str, str]]) -> str:
    if not rows:
        return "  (none)\n"
    df = pd.DataFrame(rows)
    return tabulate(df, headers="keys", tablefmt="psql", showindex=False) + "\n"


def render_help(name: str, *, as_json: bool = False) -> str:
    """Format the help dict for ``name`` as a printable string.

    Sections, in order: 名称 / 说明 / 输入参数 / 输出参数 / 备注.
    Missing or empty sections are skipped, except 输入/输出 which print
    "(none)" so the user can see the API exists but has no documented params.

    When ``as_json`` is true, return the raw help document as pretty-printed
    JSON instead of a human-readable table block.
    """
    data = load_help(name)
    if data is None:
        if as_json:
            return json.dumps(
                {"error": f"No help available for {name!r}."},
                ensure_ascii=False,
                indent=2,
            ) + "\n"
        return (
            f"No help available for {name!r}.\n"
            "Check the name against `tushare list` or "
            "https://tushare.pro/document/2\n"
        )

    if as_json:
        return json.dumps(data, ensure_ascii=False, indent=2) + "\n"

    out: list[str] = []
    title = data.get("title") or name
    out.append(f"# {name}  —  {title}\n")
    if data.get("description"):
        out.append(data["description"] + "\n")
    if data.get("category"):
        out.append(f"类别: {data['category']}\n")

    inputs = data.get("inputs") or []
    if inputs:
        out.append("\n输入参数\n" + _table(inputs))
    else:
        out.append("\n输入参数\n  (none)\n")

    outputs = data.get("outputs") or []
    if outputs:
        out.append("\n输出参数\n" + _table(outputs))
    else:
        out.append("\n输出参数\n  (none)\n")

    for note in data.get("notes") or []:
        out.append(f"\n注: {note}\n")

    return "\n".join(out)


__all__ = ["load_help", "render_help"]
