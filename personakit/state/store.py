"""JSON-backed storage for recent user state."""

from __future__ import annotations

from pathlib import Path

from personakit.constants import DEFAULT_DATA_DIR, STATE_FILENAME
from personakit.state.models import RecentState
from personakit.storage.json_store import exists, load_json, save_json
from personakit.types import PathLike
from personakit.utils import build_user_dir


class StateStore:
    """Persist and retrieve recent user state."""

    def __init__(self, data_dir: PathLike = DEFAULT_DATA_DIR) -> None:
        self.data_dir = Path(data_dir)

    def path_for(self, user_id: str) -> Path:
        return build_user_dir(self.data_dir, user_id) / STATE_FILENAME

    def save(self, state: RecentState) -> RecentState:
        save_json(self.path_for(state.user_id), state.model_dump(mode="json"))
        return state

    def load(self, user_id: str) -> RecentState | None:
        path = self.path_for(user_id)
        if not exists(path):
            return None
        return RecentState.model_validate(load_json(path))
