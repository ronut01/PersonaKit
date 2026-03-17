"""Demonstrate before/after policy changes driven by feedback."""

from personakit import MemoryPattern, PersonaKit
from personakit.runtime import render_behavior_block


def main() -> None:
    user_id = "feedback_user"
    task_type = "recommendation"
    recent_input = "Recommend one project planning tool for a small team."
    pk = PersonaKit(data_dir="data")

    pk.ingest_profile(
        user_id=user_id,
        profile={
            "tone": "calm",
            "formality": 0.55,
            "directness": 0.62,
            "verbosity": 0.62,
            "structure_preference": 0.75,
            "caution": 0.58,
            "decision_style": "balanced",
            "preferences": {"likes_summaries_first": True},
            "avoid_patterns": ["long disclaimers"],
        },
    )
    pk.update_recent_state(
        user_id=user_id,
        state={
            "busy": True,
            "needs_concise_output": True,
            "current_goal": "choose one tool this week",
        },
    )
    pk.add_memory_patterns(
        user_id=user_id,
        patterns=[
            MemoryPattern(type="decision", pattern="Prefer practical options with low onboarding cost.", weight=0.9),
            MemoryPattern(type="decision", pattern="State the recommendation before alternatives.", weight=0.82),
            MemoryPattern(type="writing", pattern="Lead with the conclusion.", weight=0.8),
        ],
    )

    before = pk.build_behavior_policy(user_id=user_id, task_type=task_type, recent_input=recent_input)
    print("=== BEFORE FEEDBACK ===")
    print(render_behavior_block(before))
    print()

    feedback = pk.record_feedback(
        user_id=user_id,
        task_id="demo_feedback_001",
        task_type=task_type,
        recent_input=recent_input,
        feedback={
            "label": "not_direct_enough",
            "notes": "The recommendation still sounds too softened.",
        },
    )

    after = pk.build_behavior_policy(user_id=user_id, task_type=task_type, recent_input=recent_input)
    print("=== FEEDBACK APPLIED ===")
    print(feedback.application_summary.explanation if feedback.application_summary else "No summary available.")
    print()
    print("=== AFTER FEEDBACK ===")
    print(render_behavior_block(after))
    print()
    print(pk.explain_behavior_policy(user_id=user_id, task_type=task_type, recent_input=recent_input))


if __name__ == "__main__":
    main()
