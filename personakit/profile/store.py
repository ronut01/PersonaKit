"""JSON-backed storage for identity profiles."""

from __future__ import annotations

from pathlib import Path

from personakit.constants import DEFAULT_DATA_DIR, PROFILE_FILENAME
from personakit.profile.models import IdentityProfile
from personakit.storage.json_store import exists, load_json, save_json
from personakit.types import PathLike
from personakit.utils import build_user_dir


class ProfileStore:
    """Persist and retrieve user identity profiles."""

    def __init__(self, data_dir: PathLike = DEFAULT_DATA_DIR) -> None:
        self.data_dir = Path(data_dir)

    def path_for(self, user_id: str) -> Path:
        return build_user_dir(self.data_dir, user_id) / PROFILE_FILENAME

    def save(self, profile: IdentityProfile) -> IdentityProfile:
        save_json(self.path_for(profile.user_id), profile.model_dump(mode="json"))
        return profile

    def load(self, user_id: str) -> IdentityProfile | None:
        path = self.path_for(user_id)
        if not exists(path):
            return None
        return IdentityProfile.model_validate(load_json(path))
