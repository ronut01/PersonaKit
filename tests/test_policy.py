from pathlib import Path

from personakit import PersonaKit


def _build_personakit(tmp_path: Path) -> PersonaKit:
    pk = PersonaKit(data_dir=tmp_path / "data")
    pk.ingest_profile(
        "demo_user",
        {
            "tone": "calm",
            "formality": 0.45,
            "directness": 0.82,
            "verbosity": 0.75,
            "structure_preference": 0.8,
            "caution": 0.72,
            "decision_style": "pragmatic",
            "preferences": {"likes_summaries_first": True},
            "avoid_patterns": ["long disclaimers"],
        },
    )
    pk.update_recent_state(
        "demo_user",
        {
            "busy": True,
            "needs_concise_output": True,
            "current_goal": "make a recommendation quickly",
        },
    )
    pk.add_memory_patterns(
        "demo_user",
        [
            {"type": "decision", "pattern": "Prefer practical options with low switching cost.", "weight": 0.95},
            {"type": "decision", "pattern": "State the recommendation before alternatives.", "weight": 0.82},
            {"type": "decision", "pattern": "Explore every option in depth before choosing.", "weight": 0.1},
            {"type": "writing", "pattern": "Open with the conclusion.", "weight": 0.88},
            {"type": "avoid", "pattern": "long side-by-side comparisons", "weight": 0.8},
        ],
    )
    return pk


def test_task_type_changes_policy_contents(tmp_path: Path) -> None:
    pk = _build_personakit(tmp_path)

    email_policy = pk.build_behavior_policy("demo_user", "email_draft")
    short_reply_policy = pk.build_behavior_policy("demo_user", "short_reply")
    recommendation_policy = pk.build_behavior_policy("demo_user", "recommendation")

    assert any("next step" in rule.lower() for rule in email_policy.structure)
    assert any("one or two short sentences" in rule.lower() for rule in short_reply_policy.structure)
    assert any(
        "final recommendation" in rule.lower() or "commit to one recommendation" in rule.lower()
        for rule in recommendation_policy.decision_bias
    )

    assert any("task_type=email_draft" in item.sources for item in email_policy.explanations["structure"])
    assert any("task_type=short_reply" in item.sources for item in short_reply_policy.explanations["structure"])
    assert any("task_type=recommendation" in item.sources for item in recommendation_policy.explanations["decision_bias"])


def test_memory_selection_prefers_higher_weight_patterns(tmp_path: Path) -> None:
    pk = _build_personakit(tmp_path)
    policy = pk.build_behavior_policy("demo_user", "recommendation")

    decision_rules = policy.decision_bias
    decision_explanations = policy.explanations["decision_bias"]

    assert any("Prefer practical options with low switching cost." in rule for rule in decision_rules)
    assert any("State the recommendation before alternatives." in rule for rule in decision_rules)
    assert all("Explore every option in depth before choosing." not in rule for rule in decision_rules)
    assert "Prefer practical options with low switching cost." in policy.selected_memory_patterns

    selected_sources = [
        source
        for item in decision_explanations
        for source in item.sources
        if source.startswith("selected from") or source.startswith("selected for recommendation")
    ]
    assert selected_sources


def test_explanations_include_task_type_and_state_priority(tmp_path: Path) -> None:
    pk = _build_personakit(tmp_path)
    explanation = pk.explain_behavior_policy("demo_user", "recommendation", recent_input="Need one clear recommendation.")

    assert "task_type=recommendation" in explanation
    assert "selected from decision patterns by highest weight" in explanation
    assert "Recent state prioritized concision" in explanation or "Recent state strengthened concise" in explanation
