"""Feedback schemas."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field


class FeedbackTraitChange(BaseModel):
    """A bounded profile trait update produced by feedback."""

    model_config = ConfigDict(extra="forbid")

    trait: str
    before: float
    after: float
    delta: float
    reason: str


class FeedbackMemoryChange(BaseModel):
    """A bounded memory-weight update produced by feedback."""

    model_config = ConfigDict(extra="forbid")

    pattern: str
    before_weight: float
    after_weight: float
    delta: float
    reason: str


class FeedbackApplicationSummary(BaseModel):
    """Inspectable summary of how feedback was applied."""

    model_config = ConfigDict(extra="forbid")

    label: str
    task_type: str | None = None
    selected_memory_patterns: list[str] = Field(default_factory=list)
    profile_changes: list[FeedbackTraitChange] = Field(default_factory=list)
    memory_changes: list[FeedbackMemoryChange] = Field(default_factory=list)
    expected_policy_effects: list[str] = Field(default_factory=list)
    explanation: str


class FeedbackRecord(BaseModel):
    """A user feedback event tied to a task execution."""

    model_config = ConfigDict(extra="forbid")

    user_id: str
    task_id: str
    label: str
    task_type: str | None = None
    notes: str | None = None
    created_at: str
    application_summary: FeedbackApplicationSummary | None = None
