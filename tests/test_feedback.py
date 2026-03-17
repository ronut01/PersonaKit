from pathlib import Path

from personakit import PersonaKit
from personakit.feedback.updater import load_feedback_records
from personakit.memory.store import MemoryStore
from personakit.profile.store import ProfileStore


def _build_feedback_user(tmp_path: Path) -> PersonaKit:
    pk = PersonaKit(data_dir=tmp_path / "data")
    pk.ingest_profile(
        "feedback_user",
        {
            "tone": "calm",
            "formality": 0.74,
            "directness": 0.62,
            "verbosity": 0.74,
            "structure_preference": 0.72,
            "caution": 0.55,
            "decision_style": "balanced",
            "preferences": {"likes_summaries_first": True},
        },
    )
    pk.add_memory_patterns(
        "feedback_user",
        [
            {"type": "decision", "pattern": "Prefer practical options with low switching cost.", "weight": 0.9},
            {"type": "decision", "pattern": "State the recommendation before alternatives.", "weight": 0.8},
            {"type": "decision", "pattern": "Explore every option in depth before choosing.", "weight": 0.2},
            {"type": "writing", "pattern": "Lead with the conclusion.", "weight": 0.75},
        ],
    )
    return pk


def test_too_wordy_reduces_verbosity_and_persists(tmp_path: Path) -> None:
    pk = _build_feedback_user(tmp_path)
    before_policy = pk.build_behavior_policy("feedback_user", "recommendation")
    record = pk.record_feedback(
        user_id="feedback_user",
        task_id="fb_001",
        task_type="recommendation",
        feedback={"label": "too_wordy", "notes": "Still too detailed."},
    )
    profile = ProfileStore(tmp_path / "data").load("feedback_user")
    after_policy = pk.build_behavior_policy("feedback_user", "recommendation")

    assert profile is not None
    assert profile.verbosity == 0.66
    assert any(change.trait == "verbosity" for change in record.application_summary.profile_changes)
    assert any("Include enough detail" in rule for rule in before_policy.structure)
    assert all("Include enough detail" not in rule for rule in after_policy.structure)


def test_too_formal_reduces_formality(tmp_path: Path) -> None:
    pk = _build_feedback_user(tmp_path)
    before_policy = pk.build_behavior_policy("feedback_user", "email_draft")
    record = pk.record_feedback(
        user_id="feedback_user",
        task_id="fb_002",
        task_type="email_draft",
        feedback={"label": "too_formal"},
    )
    profile = ProfileStore(tmp_path / "data").load("feedback_user")
    after_policy = pk.build_behavior_policy("feedback_user", "email_draft")

    assert profile is not None
    assert profile.formality == 0.66
    assert any(change.trait == "formality" for change in record.application_summary.profile_changes)
    assert any("formal and polished" in rule.lower() for rule in before_policy.voice)
    assert all("formal and polished" not in rule.lower() for rule in after_policy.voice)


def test_not_direct_enough_increases_directness(tmp_path: Path) -> None:
    pk = _build_feedback_user(tmp_path)
    before_policy = pk.build_behavior_policy("feedback_user", "recommendation")
    record = pk.record_feedback(
        user_id="feedback_user",
        task_id="fb_003",
        task_type="recommendation",
        feedback={"label": "not_direct_enough"},
    )
    profile = ProfileStore(tmp_path / "data").load("feedback_user")
    after_policy = pk.build_behavior_policy("feedback_user", "recommendation")

    assert profile is not None
    assert profile.directness == 0.7
    assert any(change.trait == "directness" for change in record.application_summary.profile_changes)
    assert all("State the main point early." not in rule for rule in before_policy.voice)
    assert any("State the main point early." in rule for rule in after_policy.voice)


def test_more_like_me_changes_selected_memory_weights(tmp_path: Path) -> None:
    pk = _build_feedback_user(tmp_path)
    before_policy = pk.build_behavior_policy(
        "feedback_user",
        "recommendation",
        recent_input="Need one practical recommendation.",
    )
    record = pk.record_feedback(
        user_id="feedback_user",
        task_id="fb_004",
        task_type="recommendation",
        recent_input="Need one practical recommendation.",
        feedback={"label": "more_like_me"},
    )
    memory_set = MemoryStore(tmp_path / "data").load("feedback_user")

    selected = set(before_policy.selected_memory_patterns)
    changed_patterns = {change.pattern for change in record.application_summary.memory_changes}
    weights = {pattern.pattern: pattern.weight for pattern in memory_set.patterns}

    assert changed_patterns
    assert changed_patterns.issubset(selected)
    assert weights["Prefer practical options with low switching cost."] == 0.95
    assert weights["State the recommendation before alternatives."] == 0.85


def test_less_like_me_and_summary_are_inspectable(tmp_path: Path) -> None:
    pk = _build_feedback_user(tmp_path)
    record = pk.record_feedback(
        user_id="feedback_user",
        task_id="fb_005",
        task_type="recommendation",
        recent_input="Need one practical recommendation.",
        feedback={"label": "less_like_me"},
    )

    assert record.application_summary is not None
    assert record.application_summary.memory_changes
    assert "Applied feedback label=less_like_me." in record.application_summary.explanation
    assert "Expected next-policy effects:" in record.application_summary.explanation
    stored = load_feedback_records("feedback_user", tmp_path / "data")
    assert stored[-1].application_summary is not None


def test_good_style_wrong_decision_targets_decision_logic(tmp_path: Path) -> None:
    pk = _build_feedback_user(tmp_path)
    record = pk.record_feedback(
        user_id="feedback_user",
        task_id="fb_006",
        task_type="recommendation",
        recent_input="Need one practical recommendation.",
        feedback={"label": "good_style_wrong_decision"},
    )
    profile = ProfileStore(tmp_path / "data").load("feedback_user")

    assert profile is not None
    assert profile.caution == 0.6
    assert any(change.trait == "caution" for change in record.application_summary.profile_changes)
    assert all("decision" in change.reason.lower() for change in record.application_summary.memory_changes)
