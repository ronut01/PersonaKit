from pathlib import Path

from personakit import IdentityProfile, PersonaKit, RecentState
from personakit.feedback.updater import load_feedback_records


def test_personakit_ingestion_and_policy_building(tmp_path: Path) -> None:
    pk = PersonaKit(data_dir=tmp_path / "data")

    profile = pk.ingest_profile(
        "demo_user",
        {
            "tone": "calm",
            "formality": 0.45,
            "directness": 0.85,
            "verbosity": 0.35,
            "structure_preference": 0.8,
            "caution": 0.65,
            "decision_style": "pragmatic",
            "preferences": {"likes_summaries_first": True, "dislikes_overexplaining": True},
            "avoid_patterns": ["overly enthusiastic language"],
        },
    )
    state = pk.update_recent_state(
        "demo_user",
        RecentState(
            user_id="demo_user",
            busy=True,
            needs_concise_output=True,
            current_goal="reply quickly",
        ),
    )
    patterns = pk.add_memory_patterns(
        "demo_user",
        [
            {"type": "writing", "pattern": "Lead with the conclusion", "weight": 0.9},
            {"type": "decision", "pattern": "Favor practical next steps", "weight": 0.8},
        ],
    )

    policy = pk.build_behavior_policy(
        user_id="demo_user",
        task_type="email_draft",
        recent_input="Need a concise reply.",
    )

    assert isinstance(profile, IdentityProfile)
    assert isinstance(state, RecentState)
    assert len(patterns) == 2
    assert policy.task_type == "email_draft"
    assert any("summary" in item.lower() or "conclusion" in item.lower() for item in policy.structure)
    assert any("pragmatic" in item.lower() for item in policy.decision_bias)
    assert "decision_bias" in policy.explanations
    assert any(item.sources for item in policy.explanations["decision_bias"])
    assert any("profile.decision_style=pragmatic" in item.sources for item in policy.explanations["decision_bias"])


def test_condition_prompt_feedback_and_explanation(tmp_path: Path) -> None:
    pk = PersonaKit(data_dir=tmp_path / "data")
    pk.ingest_profile(
        "demo_user",
        {
            "tone": "neutral",
            "formality": 0.5,
            "directness": 0.7,
            "verbosity": 0.4,
            "structure_preference": 0.7,
            "caution": 0.5,
            "decision_style": "balanced",
        },
    )

    policy = pk.build_behavior_policy("demo_user", "short_reply")
    prompt = pk.condition_system_prompt("Write a short reply.", policy)
    feedback = pk.record_feedback(
        user_id="demo_user",
        task_id="task_001",
        feedback={"label": "more_like_me", "notes": "Good structure."},
    )
    explanation = pk.explain_behavior_policy("demo_user", "short_reply", recent_input="Need one clear answer.")

    assert "Write a short reply." in prompt
    assert "Behavior Policy" in prompt
    assert "Policy Rationale:" in prompt
    assert "Voice:" in prompt
    assert feedback.label == "more_like_me"
    assert feedback.created_at
    assert len(load_feedback_records("demo_user", tmp_path / "data")) == 1
    assert "Voice rule:" in explanation
    assert "Decision bias:" in explanation
    assert "profile.directness=0.70" in explanation or "profile.directness=0.7" in explanation
    assert "recent_input=Need one clear answer." in explanation
