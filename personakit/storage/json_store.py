"""Minimal JSON persistence utilities."""

from __future__ import annotations

import json
from pathlib import Path

from personakit.types import JSONValue, PathLike


def ensure_parent_dir(path: PathLike) -> None:
    """Create the parent directory for a path if it does not exist."""
    Path(path).parent.mkdir(parents=True, exist_ok=True)


def exists(path: PathLike) -> bool:
    """Return True when a path exists on disk."""
    return Path(path).exists()


def load_json(path: PathLike) -> JSONValue:
    """Load JSON data from disk."""
    with Path(path).open("r", encoding="utf-8") as handle:
        return json.load(handle)


def save_json(path: PathLike, data: JSONValue) -> None:
    """Write JSON data to disk with a stable, readable layout."""
    ensure_parent_dir(path)
    with Path(path).open("w", encoding="utf-8") as handle:
        json.dump(data, handle, indent=2, sort_keys=True)
        handle.write("\n")
