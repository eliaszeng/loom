"""Raw event data model for ingested information."""

from datetime import UTC, datetime
from enum import Enum
from typing import Any
from uuid import uuid4

from pydantic import BaseModel, Field


class SourceType(str, Enum):
    """Source type classification for raw events."""

    ANNOUNCEMENT = "announcement"
    NEWS = "news"
    RESEARCH = "research"
    POLICY = "policy"
    OVERSEAS = "overseas"


class ProcessingStatus(str, Enum):
    """Processing pipeline status for raw events."""

    PENDING = "pending"
    SCOUT_DONE = "scout_done"
    ANALYST_DONE = "analyst_done"
    ARCHIVED = "archived"


class RawEvent(BaseModel):
    """A raw event ingested from an external source.

    Represents unprocessed information before any fact extraction or analysis.
    """

    event_id: str = Field(
        default_factory=lambda: str(uuid4()),
        description="Unique event identifier",
    )
    source_type: SourceType = Field(
        description="Classification of the information source",
    )
    source_url: str = Field(
        default="",
        description="URL of the original source",
    )
    source_credibility: float = Field(
        ge=0.0,
        le=1.0,
        description="Credibility score of the source (0.0 to 1.0)",
    )
    raw_content: str = Field(
        description="Full raw text content",
    )
    raw_title: str = Field(
        default="",
        description="Title or headline of the source",
    )
    published_at: datetime | None = Field(
        default=None,
        description="When the source was originally published",
    )
    ingested_at: datetime = Field(
        default_factory=lambda: datetime.now(UTC),
        description="When the event was ingested into the system",
    )
    processing_status: ProcessingStatus = Field(
        default=ProcessingStatus.PENDING,
        description="Current processing pipeline status",
    )
    metadata: dict[str, Any] = Field(
        default_factory=dict,
        description="Additional metadata (stock codes, tags, etc.)",
    )
