"""Audit record data model for tracking system actions."""

from datetime import UTC, datetime
from typing import Any
from uuid import uuid4

from pydantic import BaseModel, Field


class AuditRecord(BaseModel):
    """An audit trail record for system actions.

    Tracks all significant actions taken by agents for accountability
    and debugging purposes.
    """

    record_id: str = Field(
        default_factory=lambda: str(uuid4()),
        description="Unique audit record identifier",
    )
    agent_name: str = Field(
        description="Name of the agent that performed the action",
    )
    action: str = Field(
        description="Description of the action performed",
    )
    target_id: str = Field(
        default="",
        description="ID of the entity being acted upon",
    )
    target_type: str = Field(
        default="",
        description="Type of the target entity (raw_event, fact, hypothesis)",
    )
    details: dict[str, Any] = Field(
        default_factory=dict,
        description="Additional action details",
    )
    trace_id: str = Field(
        default="",
        description="Trace ID for request-level tracing",
    )
    created_at: datetime = Field(
        default_factory=lambda: datetime.now(UTC),
        description="When the action was performed",
    )
