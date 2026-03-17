"""Inspect a Stage 2 behavior policy and explanation."""

from personakit import PersonaKit
from personakit.runtime import render_behavior_block


def main() -> None:
    recent_input = "User wants a recommendation, not a survey of options."
    pk = PersonaKit(data_dir="data")
    pk.ingest_profile(
        user_id="inspect_user",
        profile={
            "tone": "direct",
            "formality": 0.5,
            "directness": 0.9,
            "verbosity": 0.4,
            "structure_preference": 0.7,
            "caution": 0.6,
            "decision_style": "pragmatic",
            "preferences": {"likes_summaries_first": True, "dislikes_overexplaining": True},
        },
    )
    pk.add_memory_patterns(
        user_id="inspect_user",
        patterns=[
            {"type": "decision", "pattern": "Prefer practical next steps.", "weight": 0.85},
            {"type": "avoid", "pattern": "long disclaimers", "weight": 0.7},
        ],
    )

    policy = pk.build_behavior_policy(
        user_id="inspect_user",
        task_type="recommendation",
        recent_input=recent_input,
    )

    print(policy.model_dump_json(indent=2))
    print()
    print(render_behavior_block(policy))
    print()
    print(pk.explain_behavior_policy("inspect_user", "recommendation", recent_input=recent_input))


if __name__ == "__main__":
    main()
