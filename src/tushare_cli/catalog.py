"""Load the bundled Tushare API catalog (name → Chinese description)."""

from __future__ import annotations

import json
from importlib.resources import files
from typing import Mapping


def load_catalog() -> Mapping[str, Mapping[str, str]]:
    """Return the bundled API catalog as ``{category: {api_name: description}}``.

    The catalog is shipped as ``tushare_cli/data/apis.json`` and exposed via
    :mod:`importlib.resources` so it works for both editable installs and
    regular wheel installs.
    """
    path = files("tushare_cli.data").joinpath("apis.json")
    with path.open("r", encoding="utf-8") as fh:
        data = json.load(fh)
    if not isinstance(data, dict):
        raise ValueError(
            f"apis.json must be a JSON object at the top level, got {type(data).__name__}"
        )
    return data


__all__ = ["load_catalog"]
