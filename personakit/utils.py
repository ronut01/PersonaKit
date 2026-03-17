"""Small utilities used by storage and core modules."""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path

from .constants import USERS_DIRNAME
from .types import PathLike


def normalize_user_id(user_id: str) -> str:
    """Return a filesystem-safe representation of a user id."""
    cleaned = user_id.strip()
    if not cleaned:
        raise ValueError("user_id must not be empty")
    return "".join(char if char.isalnum() or char in {"-", "_", "."} else "_" for char in cleaned)


def build_user_dir(data_dir: PathLike, user_id: str) -> Path:
    """Build the storage directory for a user."""
    return Path(data_dir) / USERS_DIRNAME / normalize_user_id(user_id)


def utc_timestamp() -> str:
    """Return a UTC ISO-8601 timestamp for new records."""
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def unique_ordered(values: list[str]) -> list[str]:
    """Return values without duplicates while preserving order."""
    seen: set[str] = set()
    ordered: list[str] = []
    for value in values:
        if value not in seen:
            seen.add(value)
            ordered.append(value)
    return ordered
