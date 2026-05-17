"""Extracted fact data model for structured facts from Scout."""

from datetime import UTC, datetime
from uuid import uuid4

from pydantic import BaseModel, Field


class ExtractedFact(BaseModel):
    """A structured fact extracted from a raw event by Scout.

    Represents a single factual claim with traceability back to the source.
    """

    fact_id: str = Field(
        default_factory=lambda: str(uuid4()),
        description="Unique fact identifier",
    )
    event_id: str = Field(
        description="ID of the source raw event",
    )
    subject: str = Field(
        description="Subject of the fact (company name, product, technology)",
    )
    predicate: str = Field(
        description="Standardized predicate (e.g. '营收同比', '宣布', '供应')",
    )
    object: str = Field(
        description="Object of the fact (specific value, name)",
    )
    fact_time: datetime | None = Field(
        default=None,
        description="When the fact occurred (if time-sensitive)",
    )
    confidence: float = Field(
        ge=0.0,
        le=1.0,
        description="Confidence score for this extraction (0.0 to 1.0)",
    )
    raw_quote: str = Field(
        description="Verbatim quote from the original source",
    )
    matched_graph_nodes: list[str] = Field(
        default_factory=list,
        description="Entities from the knowledge graph matched by this fact",
    )
    extracted_at: datetime = Field(
        default_factory=lambda: datetime.now(UTC),
        description="When the fact was extracted",
    )
