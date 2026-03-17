"""Recent state schema."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field


class RecentState(BaseModel):
    """Temporary user or session state that affects current behavior."""

    model_config = ConfigDict(extra="forbid")

    user_id: str
    session_id: str | None = None
    busy: bool = False
    low_energy: bool = False
    needs_concise_output: bool = False
    current_goal: str | None = None
    temporary_constraints: list[str] = Field(default_factory=list)
