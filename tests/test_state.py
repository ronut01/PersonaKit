from pathlib import Path

from personakit.state.models import RecentState
from personakit.state.store import StateStore


def test_recent_state_defaults() -> None:
    state = RecentState(user_id="demo_user")

    assert state.busy is False
    assert state.low_energy is False
    assert state.needs_concise_output is False
    assert state.temporary_constraints == []


def test_state_store_round_trip(tmp_path: Path) -> None:
    store = StateStore(tmp_path / "data")
    state = RecentState(
        user_id="demo_user",
        session_id="sess_001",
        busy=True,
        needs_concise_output=True,
        current_goal="reply quickly",
        temporary_constraints=["avoid jargon"],
    )

    store.save(state)
    loaded = store.load("demo_user")

    assert loaded == state
