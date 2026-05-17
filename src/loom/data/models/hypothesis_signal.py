"""Hypothesis signal data model for tracking signals against hypotheses."""

from datetime import UTC, datetime
from uuid import uuid4

from pydantic import BaseModel, Field


class HypothesisSignal(BaseModel):
    """A signal that supports or contradicts a hypothesis.

    Links extracted facts to hypotheses with a directional score.
    """

    signal_id: str = Field(
        default_factory=lambda: str(uuid4()),
        description="Unique signal identifier",
    )
    hypothesis_id: str = Field(
        description="ID of the related hypothesis",
    )
    fact_id: str = Field(
        description="ID of the triggering extracted fact",
    )
    direction: float = Field(
        ge=-1.0,
        le=1.0,
        description="Signal direction: positive supports, negative contradicts",
    )
    strength: float = Field(
        ge=0.0,
        le=1.0,
        description="Signal strength (0.0 to 1.0)",
    )
    reasoning: str = Field(
        default="",
        description="Brief reasoning for the signal direction and strength",
    )
    created_at: datetime = Field(
        default_factory=lambda: datetime.now(UTC),
        description="When the signal was created",
    )
