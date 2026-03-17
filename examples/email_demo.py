"""Email drafting demo showing Stage 2 task-type rules."""

from personakit import PersonaKit
from personakit.runtime import render_behavior_block


def main() -> None:
    pk = PersonaKit(data_dir="data")
    pk.ingest_profile(
        user_id="demo_user",
        profile={
            "tone": "calm",
            "formality": 0.4,
            "directness": 0.85,
            "verbosity": 0.35,
            "structure_preference": 0.8,
            "caution": 0.55,
            "decision_style": "pragmatic",
            "preferences": {"likes_summaries_first": True},
            "avoid_patterns": ["overly polished corporate phrasing"],
        },
    )
    pk.update_recent_state(
        user_id="demo_user",
        state={
            "busy": True,
            "needs_concise_output": True,
            "current_goal": "send a quick but clear reply",
        },
    )

    policy = pk.build_behavior_policy(
        user_id="demo_user",
        task_type="email_draft",
        recent_input="Need to reply quickly and keep it human.",
    )

    print(policy.model_dump_json(indent=2))
    print()
    print(render_behavior_block(policy))
    print()
    print(pk.condition_system_prompt("Draft a reply to this email.", policy))


if __name__ == "__main__":
    main()
