"""Runtime prompt conditioning utilities."""

from __future__ import annotations

from personakit.compiler.models import BehaviorPolicy


def render_behavior_block(behavior_policy: BehaviorPolicy) -> str:
    """Render a readable behavior block from a compiled policy."""
    sections = [f'Behavior Policy for task "{behavior_policy.task_type}":']

    if behavior_policy.rationale:
        sections.extend(_format_section("Policy Rationale", behavior_policy.rationale))

    sections.extend(_format_section("Voice", behavior_policy.voice))
    sections.extend(_format_section("Structure", behavior_policy.structure))
    sections.extend(_format_section("Decision Bias", behavior_policy.decision_bias))
    sections.extend(_format_section("Avoid", behavior_policy.avoid))

    return "\n".join(sections)


def compose_system_prompt(base_prompt: str, behavior_policy: BehaviorPolicy) -> str:
    """Compose a system prompt using the rendered behavior block."""
    behavior_block = render_behavior_block(behavior_policy)
    return f"{base_prompt.strip()}\n\n{behavior_block}".strip()


def _format_section(title: str, items: list[str]) -> list[str]:
    lines = [f"{title}:"]
    lines.extend(f"- {item}" for item in items)
    return lines
