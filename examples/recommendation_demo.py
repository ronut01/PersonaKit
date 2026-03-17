"""Decision-oriented recommendation demo for Stage 2."""

from personakit import MemoryPattern, PersonaKit
from personakit.runtime import render_behavior_block


def main() -> None:
    pk = PersonaKit(data_dir="data")
    pk.ingest_profile(
        user_id="decision_user",
        profile={
            "tone": "calm",
            "formality": 0.35,
            "directness": 0.82,
            "verbosity": 0.3,
            "structure_preference": 0.65,
            "caution": 0.78,
            "decision_style": "pragmatic",
            "preferences": {"likes_summaries_first": True, "prefers_clear_recommendations": True},
            "avoid_patterns": ["long disclaimers"],
        },
    )
    pk.update_recent_state(
        user_id="decision_user",
        state={
            "busy": True,
            "needs_concise_output": True,
            "current_goal": "choose one project management vendor quickly",
        },
    )
    pk.add_memory_patterns(
        user_id="decision_user",
        patterns=[
            MemoryPattern(type="decision", pattern="Prefer practical options with low coordination cost.", weight=0.95),
            MemoryPattern(type="decision", pattern="State the recommendation before alternatives.", weight=0.82),
            MemoryPattern(type="decision", pattern="Explore every option in depth before choosing.", weight=0.2),
            MemoryPattern(type="avoid", pattern="long side-by-side comparisons", weight=0.8),
        ],
    )

    policy = pk.build_behavior_policy(
        user_id="decision_user",
        task_type="recommendation",
        recent_input="Need one recommendation for a small team adopting a tool next week.",
    )
    print(policy.model_dump_json(indent=2))
    print()
    print(render_behavior_block(policy))
    print()
    print(pk.condition_system_prompt("Recommend one vendor for the team.", policy))
    print()
    print(pk.explain_behavior_policy("decision_user", "recommendation"))


if __name__ == "__main__":
    main()
