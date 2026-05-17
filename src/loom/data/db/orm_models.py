"""SQLAlchemy ORM models mapping to the Loom data schema."""

from datetime import datetime

from sqlalchemy import (
    JSON,
    DateTime,
    Float,
    Integer,
    String,
    Text,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    """Declarative base for all ORM models."""

    pass


class RawEventORM(Base):
    """ORM model for raw_events table."""

    __tablename__ = "raw_events"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    event_id: Mapped[str] = mapped_column(String(36), unique=True, nullable=False, index=True)
    source_type: Mapped[str] = mapped_column(String(20), nullable=False)
    source_url: Mapped[str] = mapped_column(Text, default="")
    source_credibility: Mapped[float] = mapped_column(Float, nullable=False)
    raw_content: Mapped[str] = mapped_column(Text, nullable=False)
    raw_title: Mapped[str] = mapped_column(Text, default="")
    published_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    ingested_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    processing_status: Mapped[str] = mapped_column(String(20), default="pending")
    metadata_json: Mapped[dict | None] = mapped_column(JSON, nullable=True)


class ExtractedFactORM(Base):
    """ORM model for extracted_facts table."""

    __tablename__ = "extracted_facts"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    fact_id: Mapped[str] = mapped_column(String(36), unique=True, nullable=False, index=True)
    event_id: Mapped[str] = mapped_column(
        String(36), nullable=False, index=True
    )
    subject: Mapped[str] = mapped_column(Text, nullable=False)
    predicate: Mapped[str] = mapped_column(Text, nullable=False)
    object: Mapped[str] = mapped_column(Text, nullable=False)
    fact_time: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    confidence: Mapped[float] = mapped_column(Float, nullable=False)
    raw_quote: Mapped[str] = mapped_column(Text, nullable=False)
    matched_graph_nodes: Mapped[list | None] = mapped_column(JSON, nullable=True)
    extracted_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)


class HypothesisORM(Base):
    """ORM model for hypotheses table."""

    __tablename__ = "hypotheses"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    hypothesis_id: Mapped[str] = mapped_column(
        String(36), unique=True, nullable=False, index=True
    )
    title: Mapped[str] = mapped_column(Text, nullable=False)
    narrative_chain: Mapped[str] = mapped_column(Text, nullable=False)
    hypothesis_type: Mapped[str] = mapped_column(String(20), nullable=False)
    status: Mapped[str] = mapped_column(String(20), default="observing")
    confidence: Mapped[float] = mapped_column(Float, nullable=False)
    confidence_history: Mapped[list | None] = mapped_column(JSON, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    activated_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    closed_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    time_window_days: Mapped[int] = mapped_column(Integer, nullable=False)
    key_observations: Mapped[list | None] = mapped_column(JSON, nullable=True)
    falsification_conditions: Mapped[list | None] = mapped_column(JSON, nullable=True)
    target_pool: Mapped[list | None] = mapped_column(JSON, nullable=True)
    related_graph_nodes: Mapped[list | None] = mapped_column(JSON, nullable=True)


class HypothesisSignalORM(Base):
    """ORM model for hypothesis_signals table."""

    __tablename__ = "hypothesis_signals"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    signal_id: Mapped[str] = mapped_column(
        String(36), unique=True, nullable=False, index=True
    )
    hypothesis_id: Mapped[str] = mapped_column(
        String(36), nullable=False, index=True
    )
    fact_id: Mapped[str] = mapped_column(String(36), nullable=False, index=True)
    direction: Mapped[float] = mapped_column(Float, nullable=False)
    strength: Mapped[float] = mapped_column(Float, nullable=False)
    reasoning: Mapped[str] = mapped_column(Text, default="")
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)


class AuditRecordORM(Base):
    """ORM model for audit_records table."""

    __tablename__ = "audit_records"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    record_id: Mapped[str] = mapped_column(
        String(36), unique=True, nullable=False, index=True
    )
    agent_name: Mapped[str] = mapped_column(String(50), nullable=False)
    action: Mapped[str] = mapped_column(Text, nullable=False)
    target_id: Mapped[str] = mapped_column(String(36), default="")
    target_type: Mapped[str] = mapped_column(String(30), default="")
    details: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    trace_id: Mapped[str] = mapped_column(String(36), default="")
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)
