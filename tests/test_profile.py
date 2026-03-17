from pathlib import Path

import pytest
from pydantic import ValidationError

from personakit.profile.models import IdentityProfile
from personakit.profile.store import ProfileStore


def test_identity_profile_defaults() -> None:
    profile = IdentityProfile(user_id="demo_user")

    assert profile.tone == "neutral"
    assert profile.decision_style == "balanced"
    assert profile.preferences == {}
    assert profile.avoid_patterns == []


def test_identity_profile_rejects_out_of_range_values() -> None:
    with pytest.raises(ValidationError):
        IdentityProfile(user_id="demo_user", formality=1.2)


def test_profile_store_round_trip(tmp_path: Path) -> None:
    store = ProfileStore(tmp_path / "data")
    profile = IdentityProfile(
        user_id="demo_user",
        tone="calm",
        formality=0.4,
        directness=0.8,
        verbosity=0.3,
        structure_preference=0.7,
        caution=0.6,
        decision_style="pragmatic",
        preferences={"likes_summaries_first": True},
        avoid_patterns=["hype"],
    )

    store.save(profile)
    loaded = store.load("demo_user")

    assert loaded == profile
