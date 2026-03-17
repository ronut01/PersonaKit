"""Public PersonaKit interface for Stage 3."""

from __future__ import annotations

from pathlib import Path

from personakit.compiler.compiler import compile_behavior_policy
from personakit.compiler.models import BehaviorPolicy
from personakit.feedback.models import FeedbackRecord
from personakit.feedback.updater import append_feedback_record, apply_feedback, make_feedback_record
from personakit.memory.models import MemoryPattern
from personakit.memory.store import MemoryStore
from personakit.profile.models import IdentityProfile
from personakit.profile.store import ProfileStore
from personakit.runtime.conditioning import compose_system_prompt
from personakit.state.models import RecentState
from personakit.state.store import StateStore
from personakit.types import PathLike
from personakit.utils import utc_timestamp


class PersonaKit:
    """Local-first behavior-conditioning facade centered on BehaviorPolicy."""

    def __init__(self, data_dir: PathLike = "data") -> None:
        self.data_dir = Path(data_dir)
        self.profile_store = ProfileStore(self.data_dir)
        self.state_store = StateStore(self.data_dir)
        self.memory_store = MemoryStore(self.data_dir)

    def ingest_profile(self, user_id: str, profile: IdentityProfile | dict) -> IdentityProfile:
        """Validate and persist a user's identity profile."""
        if isinstance(profile, IdentityProfile):
            if profile.user_id != user_id:
                raise ValueError("profile.user_id must match the target user_id")
            model = profile
        else:
            model = IdentityProfile.model_validate({**profile, "user_id": user_id})

        return self.profile_store.save(model)

    def update_recent_state(self, user_id: str, state: RecentState | dict) -> RecentState:
        """Validate and persist a user's recent state."""
        if isinstance(state, RecentState):
            if state.user_id != user_id:
                raise ValueError("state.user_id must match the target user_id")
            model = state
        else:
            model = RecentState.model_validate({**state, "user_id": user_id})

        return self.state_store.save(model)

    def add_memory_patterns(
        self,
        user_id: str,
        patterns: list[MemoryPattern] | list[dict],
    ) -> list[MemoryPattern]:
        """Validate and append new behavior memory patterns."""
        pattern_models = [
            pattern if isinstance(pattern, MemoryPattern) else MemoryPattern.model_validate(pattern)
            for pattern in patterns
        ]
        self.memory_store.append(user_id, pattern_models)
        return pattern_models

    def build_behavior_policy(
        self,
        user_id: str,
        task_type: str,
        recent_input: str | None = None,
    ) -> BehaviorPolicy:
        """Build a deterministic Stage 3 behavior policy."""
        profile = self.profile_store.load(user_id)
        state = self.state_store.load(user_id)
        memory_set = self.memory_store.load(user_id)
        return compile_behavior_policy(
            task_type=task_type,
            profile=profile,
            state=state,
            memory_set=memory_set,
            recent_input=recent_input,
        )

    def condition_system_prompt(self, base_prompt: str, behavior_policy: BehaviorPolicy) -> str:
        """Compose a system prompt with explicit behavior policy sections."""
        return compose_system_prompt(base_prompt, behavior_policy)

    def record_feedback(
        self,
        user_id: str,
        task_id: str,
        feedback: FeedbackRecord | dict,
        task_type: str | None = None,
        recent_input: str | None = None,
    ) -> FeedbackRecord:
        """Store feedback and apply a bounded, inspectable adaptive update."""
        if isinstance(feedback, FeedbackRecord):
            if feedback.user_id != user_id:
                raise ValueError("feedback.user_id must match the target user_id")
            if feedback.task_id != task_id:
                raise ValueError("feedback.task_id must match the target task_id")
            record = feedback
        else:
            record = make_feedback_record(
                user_id=user_id,
                task_id=task_id,
                label=feedback["label"],
                notes=feedback.get("notes"),
                task_type=feedback.get("task_type", task_type),
                created_at=feedback.get("created_at", utc_timestamp()),
            )

        effective_task_type = task_type or record.task_type
        current_policy = None
        if effective_task_type:
            current_policy = self.build_behavior_policy(
                user_id=user_id,
                task_type=effective_task_type,
                recent_input=recent_input,
            )

        profile = self.profile_store.load(user_id)
        memory_set = self.memory_store.load(user_id)
        updated_profile, updated_memory_set, summary = apply_feedback(
            feedback=record,
            profile=profile,
            memory_set=memory_set,
            policy=current_policy,
        )

        self.profile_store.save(updated_profile)
        self.memory_store.save(updated_memory_set)

        persisted_record = FeedbackRecord.model_validate(
            {
                **record.model_dump(mode="json"),
                "task_type": effective_task_type or record.task_type,
                "application_summary": summary.model_dump(mode="json"),
            }
        )
        return append_feedback_record(persisted_record, data_dir=self.data_dir)

    def explain_behavior_policy(
        self,
        user_id: str,
        task_type: str,
        recent_input: str | None = None,
    ) -> str:
        """Explain the compiled policy rule-by-rule from the policy object itself."""
        policy = self.build_behavior_policy(user_id=user_id, task_type=task_type, recent_input=recent_input)
        lines = [f'Behavior policy explanation for task "{policy.task_type}":']

        if policy.rationale:
            lines.append("Policy rationale:")
            lines.extend(f"- {item}" for item in policy.rationale)

        section_labels = {
            "voice": "Voice rule",
            "structure": "Structure rule",
            "decision_bias": "Decision bias",
            "avoid": "Avoid rule",
        }

        for section_name in ("voice", "structure", "decision_bias", "avoid"):
            explanations = policy.explanations.get(section_name, [])
            if not explanations:
                continue
            for item in explanations:
                source_text = ", ".join(item.sources) if item.sources else "no explicit sources recorded"
                lines.append(f"{section_labels[section_name]}: '{item.rule}' came from {source_text}.")

        return "\n".join(lines)
