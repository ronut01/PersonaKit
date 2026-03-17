"""Feedback persistence and deterministic Stage 3 adaptation logic."""

from __future__ import annotations

from pathlib import Path

from personakit.compiler.models import BehaviorPolicy
from personakit.constants import DEFAULT_DATA_DIR, FEEDBACK_FILENAME
from personakit.feedback.models import (
    FeedbackApplicationSummary,
    FeedbackMemoryChange,
    FeedbackRecord,
    FeedbackTraitChange,
)
from personakit.memory.models import MemoryPattern, MemoryPatternSet
from personakit.profile.models import IdentityProfile
from personakit.storage.json_store import exists, load_json, save_json
from personakit.types import PathLike
from personakit.utils import build_user_dir, utc_timestamp

TRAIT_STEPS = {
    "too_wordy": ("verbosity", -0.08, "Reduce verbosity after too_wordy feedback."),
    "too_formal": ("formality", -0.08, "Reduce formality after too_formal feedback."),
    "not_direct_enough": ("directness", 0.08, "Increase directness after not_direct_enough feedback."),
    "too_indirect": ("directness", 0.08, "Increase directness after too_indirect feedback."),
}

MEMORY_STEPS = {
    "more_like_me": 0.05,
    "less_like_me": -0.05,
}


def feedback_path(data_dir: PathLike, user_id: str) -> Path:
    """Return the feedback file for a user."""
    return build_user_dir(data_dir, user_id) / FEEDBACK_FILENAME


def load_feedback_records(user_id: str, data_dir: PathLike = DEFAULT_DATA_DIR) -> list[FeedbackRecord]:
    """Load feedback records for a user."""
    path = feedback_path(data_dir, user_id)
    if not exists(path):
        return []
    raw_items = load_json(path)
    return [FeedbackRecord.model_validate(item) for item in raw_items]


def append_feedback_record(
    record: FeedbackRecord,
    data_dir: PathLike = DEFAULT_DATA_DIR,
) -> FeedbackRecord:
    """Append a feedback record to disk."""
    records = load_feedback_records(record.user_id, data_dir=data_dir)
    records.append(record)
    save_json(
        feedback_path(data_dir, record.user_id),
        [item.model_dump(mode="json") for item in records],
    )
    return record


def apply_feedback(
    feedback: FeedbackRecord,
    profile: IdentityProfile | None,
    memory_set: MemoryPatternSet,
    policy: BehaviorPolicy | None = None,
) -> tuple[IdentityProfile, MemoryPatternSet, FeedbackApplicationSummary]:
    """Apply deterministic, bounded feedback updates to profile and memory."""
    current_profile = profile or IdentityProfile(user_id=feedback.user_id)
    selected_patterns = _select_patterns_for_feedback(feedback.label, memory_set, policy)

    profile_changes: list[FeedbackTraitChange] = []
    memory_changes: list[FeedbackMemoryChange] = []
    expected_policy_effects: list[str] = []

    if feedback.label in TRAIT_STEPS:
        trait, step, reason = TRAIT_STEPS[feedback.label]
        change = _apply_trait_change(current_profile, trait, step, reason)
        profile_changes.append(change)
        expected_policy_effects.append(_trait_effect_summary(trait, change.delta))

    elif feedback.label in MEMORY_STEPS:
        delta = MEMORY_STEPS[feedback.label]
        reason = (
            "Increase weights of memory patterns that contributed to the selected policy."
            if delta > 0
            else "Decrease weights of memory patterns that contributed to the selected policy."
        )
        memory_changes.extend(_apply_memory_changes(memory_set, selected_patterns, delta, reason))
        if memory_changes:
            expected_policy_effects.append(
                "Future policies will rely more heavily on the reinforced memory patterns."
                if delta > 0
                else "Future policies will rely less heavily on the penalized memory patterns."
            )

    elif feedback.label == "good_style_wrong_decision":
        profile_changes.append(
            _apply_trait_change(
                current_profile,
                "caution",
                0.05,
                "Increase caution after good_style_wrong_decision feedback while keeping style traits stable.",
            )
        )
        decision_patterns = [pattern for pattern in selected_patterns if pattern.type == "decision"]
        memory_changes.extend(
            _apply_memory_changes(
                memory_set,
                decision_patterns,
                -0.06,
                "Reduce weights of selected decision patterns after good_style_wrong_decision feedback.",
            )
        )
        expected_policy_effects.append("Future recommendations should surface tradeoffs more carefully.")
        expected_policy_effects.append("Style-related traits remain unchanged by this feedback label.")

    explanation = render_feedback_summary(
        label=feedback.label,
        task_type=feedback.task_type,
        selected_memory_patterns=[pattern.pattern for pattern in selected_patterns],
        profile_changes=profile_changes,
        memory_changes=memory_changes,
        expected_policy_effects=expected_policy_effects,
    )

    summary = FeedbackApplicationSummary(
        label=feedback.label,
        task_type=feedback.task_type,
        selected_memory_patterns=[pattern.pattern for pattern in selected_patterns],
        profile_changes=profile_changes,
        memory_changes=memory_changes,
        expected_policy_effects=expected_policy_effects,
        explanation=explanation,
    )
    return current_profile, memory_set, summary


def render_feedback_summary(
    *,
    label: str,
    task_type: str | None,
    selected_memory_patterns: list[str],
    profile_changes: list[FeedbackTraitChange],
    memory_changes: list[FeedbackMemoryChange],
    expected_policy_effects: list[str],
) -> str:
    """Render a readable explanation of applied feedback changes."""
    lines = [f"Applied feedback label={label}."]
    if task_type:
        lines.append(f"Feedback was applied against task_type={task_type}.")
    if selected_memory_patterns:
        lines.append(
            "Selected memory context: " + ", ".join(selected_memory_patterns) + "."
        )
    if profile_changes:
        for change in profile_changes:
            lines.append(
                f"Profile trait {change.trait} changed from {change.before:.2f} to {change.after:.2f} "
                f"(delta {change.delta:+.2f}) because {change.reason}"
            )
    if memory_changes:
        for change in memory_changes:
            lines.append(
                f"Memory weight for '{change.pattern}' changed from {change.before_weight:.2f} "
                f"to {change.after_weight:.2f} (delta {change.delta:+.2f}) because {change.reason}"
            )
    if expected_policy_effects:
        lines.append("Expected next-policy effects:")
        lines.extend(f"- {effect}" for effect in expected_policy_effects)
    if len(lines) == 1:
        lines.append("No adaptive changes were applied for this feedback label.")
    return "\n".join(lines)


def make_feedback_record(
    *,
    user_id: str,
    task_id: str,
    label: str,
    notes: str | None = None,
    task_type: str | None = None,
    application_summary: FeedbackApplicationSummary | None = None,
    created_at: str | None = None,
) -> FeedbackRecord:
    """Create a validated feedback record."""
    return FeedbackRecord(
        user_id=user_id,
        task_id=task_id,
        label=label,
        task_type=task_type,
        notes=notes,
        created_at=created_at or utc_timestamp(),
        application_summary=application_summary,
    )


def _apply_trait_change(
    profile: IdentityProfile,
    trait: str,
    delta: float,
    reason: str,
) -> FeedbackTraitChange:
    before = float(getattr(profile, trait))
    after = _clamp(before + delta)
    setattr(profile, trait, after)
    return FeedbackTraitChange(
        trait=trait,
        before=before,
        after=after,
        delta=after - before,
        reason=reason,
    )


def _apply_memory_changes(
    memory_set: MemoryPatternSet,
    patterns: list[MemoryPattern],
    delta: float,
    reason: str,
) -> list[FeedbackMemoryChange]:
    changes: list[FeedbackMemoryChange] = []
    seen: set[str] = set()
    for pattern in patterns:
        if pattern.pattern in seen:
            continue
        seen.add(pattern.pattern)
        before = pattern.weight
        after = _clamp(before + delta)
        pattern.weight = after
        pattern.updated_at = utc_timestamp()
        changes.append(
            FeedbackMemoryChange(
                pattern=pattern.pattern,
                before_weight=before,
                after_weight=after,
                delta=after - before,
                reason=reason,
            )
        )
    return changes


def _select_patterns_for_feedback(
    label: str,
    memory_set: MemoryPatternSet,
    policy: BehaviorPolicy | None,
) -> list[MemoryPattern]:
    if not memory_set.patterns:
        return []

    if policy and policy.selected_memory_patterns:
        selected = [pattern for pattern in memory_set.patterns if pattern.pattern in policy.selected_memory_patterns]
        if selected:
            if label == "good_style_wrong_decision":
                decision_selected = [pattern for pattern in selected if pattern.type == "decision"]
                return decision_selected or selected
            return selected

    if label == "good_style_wrong_decision":
        decision_patterns = [pattern for pattern in memory_set.patterns if pattern.type == "decision"]
        return sorted(decision_patterns, key=lambda item: (-item.weight, item.pattern.lower()))[:2]

    return sorted(memory_set.patterns, key=lambda item: (-item.weight, item.pattern.lower()))[:2]


def _trait_effect_summary(trait: str, delta: float) -> str:
    direction = "increase" if delta > 0 else "decrease"
    if trait == "verbosity":
        return f"Future policies should {direction} the amount of detail."
    if trait == "formality":
        return f"Future policies should {direction} formality."
    if trait == "directness":
        return f"Future policies should {direction} directness."
    if trait == "caution":
        return f"Future policies should {direction} caution and tradeoff emphasis."
    return f"Future policies should reflect the updated {trait} setting."


def _clamp(value: float) -> float:
    return max(0.0, min(1.0, round(value, 4)))
