"""Memory pattern schemas."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field


class MemoryPattern(BaseModel):
    """A reusable behavior-relevant memory pattern."""

    model_config = ConfigDict(extra="forbid")

    type: str
    pattern: str
    weight: float = Field(default=0.5, ge=0.0, le=1.0)
    source: str | None = None
    updated_at: str | None = None


class MemoryPatternSet(BaseModel):
    """A collection of memory patterns for a single user."""

    model_config = ConfigDict(extra="forbid")

    user_id: str
    patterns: list[MemoryPattern] = Field(default_factory=list)
