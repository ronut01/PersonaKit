"""Stage 3 behavior policy compiler."""

from __future__ import annotations

from personakit.compiler.models import BehaviorPolicy
from personakit.compiler.rules import (
    build_avoid_rules,
    build_decision_rules,
    build_rationale,
    build_structure_rules,
    build_voice_rules,
    normalize_task_type,
)
from personakit.memory.models import MemoryPatternSet
from personakit.profile.models import IdentityProfile
from personakit.state.models import RecentState


def compile_behavior_policy(
    task_type: str,
    profile: IdentityProfile | None = None,
    state: RecentState | None = None,
    memory_set: MemoryPatternSet | None = None,
    recent_input: str | None = None,
) -> BehaviorPolicy:
    """Compile a deterministic Stage 3 behavior policy."""
    normalized_task_type = normalize_task_type(task_type)

    voice, voice_explanations = build_voice_rules(profile, state, memory_set, normalized_task_type)
    structure, structure_explanations = build_structure_rules(profile, state, memory_set, normalized_task_type)
    decision_bias, decision_explanations = build_decision_rules(
        profile,
        state,
        memory_set,
        normalized_task_type,
        recent_input,
    )
    avoid, avoid_explanations = build_avoid_rules(profile, memory_set, normalized_task_type)

    explanations = {
        "voice": voice_explanations,
        "structure": structure_explanations,
        "decision_bias": decision_explanations,
        "avoid": avoid_explanations,
    }
    selected_memory_patterns = _collect_selected_memory_patterns(explanations)

    return BehaviorPolicy(
        task_type=normalized_task_type,
        voice=voice,
        structure=structure,
        decision_bias=decision_bias,
        avoid=avoid,
        rationale=build_rationale(normalized_task_type, profile, state, explanations, recent_input),
        selected_memory_patterns=selected_memory_patterns,
        explanations=explanations,
    )


def _collect_selected_memory_patterns(explanations: dict[str, list]) -> list[str]:
    patterns: list[str] = []
    for section in explanations.values():
        for item in section:
            for source in item.sources:
                if source.startswith("memory pattern: "):
                    pattern = source.removeprefix("memory pattern: ")
                    if pattern not in patterns:
                        patterns.append(pattern)
    return patterns
