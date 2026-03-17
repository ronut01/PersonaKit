from pathlib import Path

import pytest
from pydantic import ValidationError

from personakit.memory.models import MemoryPattern
from personakit.memory.store import MemoryStore


def test_memory_pattern_rejects_out_of_range_weight() -> None:
    with pytest.raises(ValidationError):
        MemoryPattern(type="style", pattern="Avoid jargon", weight=-0.1)


def test_memory_store_save_load_and_append(tmp_path: Path) -> None:
    store = MemoryStore(tmp_path / "data")
    first = MemoryPattern(type="writing", pattern="Start with the conclusion", weight=0.9)
    second = MemoryPattern(type="decision", pattern="Prefer practical options", weight=0.8)

    store.append("demo_user", [first])
    store.append("demo_user", [second])
    loaded = store.load("demo_user")

    assert loaded.user_id == "demo_user"
    assert loaded.patterns == [first, second]
