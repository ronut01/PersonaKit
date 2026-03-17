"""Behavior policy schemas."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field


class PolicyExplanation(BaseModel):
    """Section-level explanation for a compiled policy rule."""

    model_config = ConfigDict(extra="forbid")

    rule: str
    sources: list[str] = Field(default_factory=list)


class BehaviorPolicy(BaseModel):
    """Compiled runtime instructions for agent behavior."""

    model_config = ConfigDict(extra="forbid")

    task_type: str
    voice: list[str] = Field(default_factory=list)
    structure: list[str] = Field(default_factory=list)
    decision_bias: list[str] = Field(default_factory=list)
    avoid: list[str] = Field(default_factory=list)
    rationale: list[str] = Field(default_factory=list)
    selected_memory_patterns: list[str] = Field(default_factory=list)
    explanations: dict[str, list[PolicyExplanation]] = Field(
        default_factory=lambda: {
            "voice": [],
            "structure": [],
            "decision_bias": [],
            "avoid": [],
        }
    )
