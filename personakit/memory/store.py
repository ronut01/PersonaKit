"""JSON-backed storage for behavior memory patterns."""

from __future__ import annotations

from pathlib import Path

from personakit.constants import DEFAULT_DATA_DIR, MEMORY_PATTERNS_FILENAME
from personakit.memory.models import MemoryPattern, MemoryPatternSet
from personakit.storage.json_store import exists, load_json, save_json
from personakit.types import PathLike
from personakit.utils import build_user_dir


class MemoryStore:
    """Persist and retrieve behavior memory patterns."""

    def __init__(self, data_dir: PathLike = DEFAULT_DATA_DIR) -> None:
        self.data_dir = Path(data_dir)

    def path_for(self, user_id: str) -> Path:
        return build_user_dir(self.data_dir, user_id) / MEMORY_PATTERNS_FILENAME

    def save(self, pattern_set: MemoryPatternSet) -> MemoryPatternSet:
        save_json(self.path_for(pattern_set.user_id), pattern_set.model_dump(mode="json"))
        return pattern_set

    def load(self, user_id: str) -> MemoryPatternSet:
        path = self.path_for(user_id)
        if not exists(path):
            return MemoryPatternSet(user_id=user_id)
        return MemoryPatternSet.model_validate(load_json(path))

    def append(self, user_id: str, patterns: list[MemoryPattern]) -> MemoryPatternSet:
        current = self.load(user_id)
        current.patterns.extend(patterns)
        return self.save(current)
