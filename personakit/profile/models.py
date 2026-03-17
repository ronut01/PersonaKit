"""Identity profile schema."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field


class IdentityProfile(BaseModel):
    """Relatively stable user behavior traits."""

    model_config = ConfigDict(extra="forbid")

    user_id: str
    tone: str = "neutral"
    formality: float = Field(default=0.5, ge=0.0, le=1.0)
    directness: float = Field(default=0.5, ge=0.0, le=1.0)
    verbosity: float = Field(default=0.5, ge=0.0, le=1.0)
    structure_preference: float = Field(default=0.5, ge=0.0, le=1.0)
    caution: float = Field(default=0.5, ge=0.0, le=1.0)
    decision_style: str = "balanced"
    preferences: dict[str, bool] = Field(default_factory=dict)
    avoid_patterns: list[str] = Field(default_factory=list)
