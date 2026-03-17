"""Shared lightweight type aliases."""

from __future__ import annotations

from pathlib import Path
from typing import TypeAlias

PathLike: TypeAlias = str | Path
JSONScalar: TypeAlias = str | int | float | bool | None
JSONValue: TypeAlias = JSONScalar | dict[str, "JSONValue"] | list["JSONValue"]
