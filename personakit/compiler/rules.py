"""Explicit Stage 2 rule compilation helpers."""

from __future__ import annotations

from personakit.compiler.models import PolicyExplanation
from personakit.memory.models import MemoryPattern, MemoryPatternSet
from personakit.profile.models import IdentityProfile
from personakit.state.models import RecentState

SECTION_PATTERN_TYPES = {
    "voice": {"style"},
    "structure": {"writing"},
    "decision_bias": {"decision"},
    "avoid": {"avoid"},
}

TASK_TYPE_KEYWORDS = {
    "email_draft": {"email", "draft", "opening", "closing", "follow-up", "follow up", "next step"},
    "short_reply": {"reply", "short", "brief", "quick", "concise", "plain"},
    "recommendation": {"recommend", "recommendation", "decision", "option", "tradeoff", "practical", "rank"},
}

TASK_TYPE_RULES = {
    "email_draft": {
        "voice": [
            "Sound clear, composed, and action-oriented for email.",
        ],
        "structure": [
            "Open with the main point or purpose in the first sentence.",
            "Keep paragraphs concise and easy to scan.",
            "End with a clear next step, ask, or confirmation.",
        ],
        "decision_bias": [
            "Favor clear asks and low-friction next steps.",
        ],
        "avoid": [
            "Avoid vague closings that do not say what should happen next.",
        ],
    },
    "short_reply": {
        "voice": [
            "Keep the tone conversational and lightweight.",
        ],
        "structure": [
            "Prefer one or two short sentences.",
            "Skip unnecessary setup, restatement, and sign-offs.",
        ],
        "decision_bias": [
            "Favor immediate clarity over exhaustive nuance.",
        ],
        "avoid": [
            "Avoid turning a short reply into a mini-essay.",
        ],
    },
    "recommendation": {
        "voice": [
            "Sound decisive and trustworthy when giving a recommendation.",
        ],
        "structure": [
            "State the recommendation early after a brief frame.",
            "Name the key tradeoff behind the recommendation.",
        ],
        "decision_bias": [
            "Commit to one recommendation when the signal is strong enough.",
            "Weigh tradeoffs, then state the final recommendation plainly.",
        ],
        "avoid": [
            "Avoid presenting several equivalent options without ranking them.",
        ],
    },
}


def build_voice_rules(
    profile: IdentityProfile | None,
    state: RecentState | None,
    memory_set: MemoryPatternSet | None,
    task_type: str,
) -> tuple[list[str], list[PolicyExplanation]]:
    explanations: list[PolicyExplanation] = []

    # Trait-driven rules
    if profile is None:
        _append_rule(explanations, "Use a neutral and readable tone.", ["default profile fallback"])
    else:
        _append_rule(explanations, f"Use a {profile.tone} tone.", [f"profile.tone={profile.tone}"])
        if profile.formality >= 0.7:
            _append_rule(
                explanations,
                "Keep wording formal and polished.",
                [f"profile.formality={profile.formality:.2f}"],
            )
        elif profile.formality <= 0.3:
            _append_rule(
                explanations,
                "Keep wording relaxed and natural.",
                [f"profile.formality={profile.formality:.2f}"],
            )
        else:
            _append_rule(
                explanations,
                "Balance clarity with approachability.",
                [f"profile.formality={profile.formality:.2f}"],
            )

        if profile.directness >= 0.7:
            _append_rule(
                explanations,
                "State the main point early.",
                [f"profile.directness={profile.directness:.2f}"],
            )
        elif profile.directness <= 0.3:
            _append_rule(
                explanations,
                "Use a softer lead-in before the main point.",
                [f"profile.directness={profile.directness:.2f}"],
            )

    # State-driven rules
    if state and state.low_energy:
        _append_rule(
            explanations,
            "Keep the energy calm rather than performative.",
            ["state.low_energy=true"],
        )

    # Task-type rules
    _apply_task_type_rules(explanations, task_type, "voice")

    # Memory-driven rules
    for pattern, sources in select_memory_patterns(memory_set, task_type, "voice", limit=1):
        _append_rule(explanations, f"Honor learned style pattern: {pattern.pattern}.", sources)

    return _materialize_section(explanations)


def build_structure_rules(
    profile: IdentityProfile | None,
    state: RecentState | None,
    memory_set: MemoryPatternSet | None,
    task_type: str,
) -> tuple[list[str], list[PolicyExplanation]]:
    explanations: list[PolicyExplanation] = []

    # Trait-driven rules
    if profile is None:
        _append_rule(
            explanations,
            "Keep the structure simple and easy to scan.",
            ["default profile fallback"],
        )
    else:
        if profile.structure_preference >= 0.7:
            _append_rule(
                explanations,
                "Use explicit structure with short sections or bullets when helpful.",
                [f"profile.structure_preference={profile.structure_preference:.2f}"],
            )
        elif profile.structure_preference <= 0.3:
            _append_rule(
                explanations,
                "Keep the flow natural without over-structuring.",
                [f"profile.structure_preference={profile.structure_preference:.2f}"],
            )

        if profile.verbosity >= 0.7:
            _append_rule(
                explanations,
                "Include enough detail to make the reasoning complete.",
                [f"profile.verbosity={profile.verbosity:.2f}"],
            )
        elif profile.verbosity <= 0.4:
            _append_rule(
                explanations,
                "Keep the response concise and cut filler.",
                [f"profile.verbosity={profile.verbosity:.2f}"],
            )

        if profile.preferences.get("likes_summaries_first"):
            _append_rule(
                explanations,
                "Start with a summary or conclusion before supporting detail.",
                ["profile.preferences.likes_summaries_first=true"],
            )

    # State-driven rules
    if state:
        if state.busy or state.needs_concise_output:
            sources: list[str] = []
            if state.busy:
                sources.append("state.busy=true")
            if state.needs_concise_output:
                sources.append("state.needs_concise_output=true")
            _append_rule(
                explanations,
                "Bias toward concise output for the current situation.",
                sources,
            )
        if state.current_goal:
            _append_rule(
                explanations,
                f"Optimize the structure around the current goal: {state.current_goal}.",
                [f"state.current_goal={state.current_goal}"],
            )
        for constraint in state.temporary_constraints:
            _append_rule(
                explanations,
                f"Respect the temporary constraint: {constraint}.",
                [f"state.temporary_constraints contains {constraint}"],
            )

    # Task-type rules
    _apply_task_type_rules(explanations, task_type, "structure")

    # Memory-driven rules
    for pattern, sources in select_memory_patterns(memory_set, task_type, "structure", limit=2):
        _append_rule(explanations, f"Reflect the learned writing pattern: {pattern.pattern}.", sources)

    if not explanations:
        _append_rule(explanations, "Keep the structure straightforward.", ["default structure fallback"])

    return _materialize_section(explanations)


def build_decision_rules(
    profile: IdentityProfile | None,
    state: RecentState | None,
    memory_set: MemoryPatternSet | None,
    task_type: str,
    recent_input: str | None,
) -> tuple[list[str], list[PolicyExplanation]]:
    explanations: list[PolicyExplanation] = []

    # Trait-driven rules
    if profile is None:
        _append_rule(explanations, "Use balanced judgment.", ["default profile fallback"])
    else:
        _append_rule(
            explanations,
            f"Favor a {profile.decision_style} decision style.",
            [f"profile.decision_style={profile.decision_style}"],
        )
        if profile.caution >= 0.7:
            _append_rule(
                explanations,
                "Surface risks and tradeoffs before committing.",
                [f"profile.caution={profile.caution:.2f}"],
            )
        elif profile.caution <= 0.3:
            _append_rule(
                explanations,
                "Avoid excessive hedging when the path is clear.",
                [f"profile.caution={profile.caution:.2f}"],
            )

    # State-driven rules
    if state and state.busy:
        _append_rule(
            explanations,
            "Prefer practical recommendations over broad exploration.",
            ["state.busy=true"],
        )

    # Task-type rules
    _apply_task_type_rules(explanations, task_type, "decision_bias")

    if recent_input:
        _append_rule(
            explanations,
            f"Account for the recent task framing: {recent_input}.",
            [f"recent_input={recent_input}"],
        )

    # Memory-driven rules
    for pattern, sources in select_memory_patterns(memory_set, task_type, "decision_bias", limit=2):
        _append_rule(explanations, f"Reflect the learned decision pattern: {pattern.pattern}.", sources)

    return _materialize_section(explanations)


def build_avoid_rules(
    profile: IdentityProfile | None,
    memory_set: MemoryPatternSet | None,
    task_type: str,
) -> tuple[list[str], list[PolicyExplanation]]:
    explanations: list[PolicyExplanation] = []

    # Trait-driven rules
    if profile:
        for pattern in profile.avoid_patterns:
            _append_rule(
                explanations,
                f"Avoid {pattern}.",
                [f"profile.avoid_patterns contains {pattern}"],
            )
        if profile.preferences.get("dislikes_overexplaining"):
            _append_rule(
                explanations,
                "Avoid unnecessary over-explaining.",
                ["profile.preferences.dislikes_overexplaining=true"],
            )

    # Task-type rules
    _apply_task_type_rules(explanations, task_type, "avoid")

    # Memory-driven rules
    for pattern, sources in select_memory_patterns(memory_set, task_type, "avoid", limit=2):
        _append_rule(explanations, f"Avoid {pattern.pattern}.", sources)

    if not explanations:
        _append_rule(
            explanations,
            "Avoid behavior that conflicts with the visible user signals.",
            ["default avoid fallback"],
        )

    return _materialize_section(explanations)


def build_rationale(
    task_type: str,
    profile: IdentityProfile | None,
    state: RecentState | None,
    explanations_by_section: dict[str, list[PolicyExplanation]],
    recent_input: str | None,
) -> list[str]:
    rationale = [f"Applied task-specific compilation for task_type={task_type}."]

    if profile:
        rationale.append("Derived voice, structure, and decision cues from the identity profile.")

    if state and (state.needs_concise_output or state.busy):
        if profile and profile.verbosity >= 0.6:
            rationale.append("Recent state prioritized concision over the user's more detailed baseline.")
        else:
            rationale.append("Recent state strengthened concise and fast-moving behavior.")
    elif state:
        rationale.append("Adjusted the policy using recent session state.")

    selected_memory_rules = sum(
        1
        for section in explanations_by_section.values()
        for item in section
        if any(source.startswith("selected from") for source in item.sources)
    )
    if selected_memory_rules:
        rationale.append(
            f"Selected {selected_memory_rules} memory-driven rules using weight, section match, and task relevance."
        )

    if recent_input:
        rationale.append("Considered the recent task framing provided at runtime.")

    return rationale


def select_memory_patterns(
    memory_set: MemoryPatternSet | None,
    task_type: str,
    section: str,
    limit: int,
) -> list[tuple[MemoryPattern, list[str]]]:
    """Select a small number of section-relevant memory patterns."""
    if memory_set is None or not memory_set.patterns:
        return []

    keywords = TASK_TYPE_KEYWORDS.get(task_type, set())
    allowed_types = SECTION_PATTERN_TYPES[section]
    scored: list[tuple[float, float, str, MemoryPattern, list[str]]] = []

    for pattern in memory_set.patterns:
        pattern_text = pattern.pattern.lower()
        type_match = pattern.type in allowed_types
        task_relevant = any(keyword in pattern_text for keyword in keywords)

        if not type_match and not task_relevant:
            continue

        score = pattern.weight
        reasons = [
            f"memory pattern: {pattern.pattern}",
            f"selected from {pattern.type} patterns by highest weight",
        ]

        if type_match:
            score += 1.0
            reasons.append(f"selected for {section} section type match")
        if task_relevant:
            score += 0.35
            reasons.append(f"selected for {task_type} task relevance")

        scored.append((score, pattern.weight, pattern.pattern.lower(), pattern, reasons))

    scored.sort(key=lambda item: (-item[0], -item[1], item[2]))
    return [(pattern, reasons) for _, _, _, pattern, reasons in scored[:limit]]


def normalize_task_type(task_type: str) -> str:
    """Map known aliases to the supported Stage 2 task types."""
    aliases = {
        "vendor_recommendation": "recommendation",
        "policy_inspect": "recommendation",
    }
    return aliases.get(task_type, task_type)


def _apply_task_type_rules(
    explanations: list[PolicyExplanation],
    task_type: str,
    section: str,
) -> None:
    for rule in TASK_TYPE_RULES.get(task_type, {}).get(section, []):
        _append_rule(explanations, rule, [f"task_type={task_type}"])


def _append_rule(
    explanations: list[PolicyExplanation],
    rule: str,
    sources: list[str],
) -> None:
    for item in explanations:
        if item.rule == rule:
            for source in sources:
                if source not in item.sources:
                    item.sources.append(source)
            return

    explanations.append(PolicyExplanation(rule=rule, sources=sources))


def _materialize_section(
    explanations: list[PolicyExplanation],
) -> tuple[list[str], list[PolicyExplanation]]:
    return [item.rule for item in explanations], explanations
