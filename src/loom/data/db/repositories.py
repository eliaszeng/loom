"""Repository classes for database CRUD operations."""

from datetime import UTC, datetime

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from loom.data.db.orm_models import (
    AuditRecordORM,
    ExtractedFactORM,
    HypothesisORM,
    HypothesisSignalORM,
    RawEventORM,
)
from loom.data.models.audit_record import AuditRecord
from loom.data.models.extracted_fact import ExtractedFact
from loom.data.models.hypothesis import Hypothesis
from loom.data.models.hypothesis_signal import HypothesisSignal
from loom.data.models.raw_event import RawEvent


def _raw_event_to_orm(event: RawEvent) -> RawEventORM:
    """Convert a Pydantic RawEvent to an ORM model."""
    return RawEventORM(
        event_id=event.event_id,
        source_type=event.source_type.value,
        source_url=event.source_url,
        source_credibility=event.source_credibility,
        raw_content=event.raw_content,
        raw_title=event.raw_title,
        published_at=event.published_at,
        ingested_at=event.ingested_at,
        processing_status=event.processing_status.value,
        metadata_json=event.metadata,
    )


def _orm_to_raw_event(orm: RawEventORM) -> RawEvent:
    """Convert an ORM model to a Pydantic RawEvent."""
    return RawEvent(
        event_id=orm.event_id,
        source_type=orm.source_type,
        source_url=orm.source_url,
        source_credibility=orm.source_credibility,
        raw_content=orm.raw_content,
        raw_title=orm.raw_title,
        published_at=orm.published_at,
        ingested_at=orm.ingested_at,
        processing_status=orm.processing_status,
        metadata=orm.metadata_json or {},
    )


def _fact_to_orm(fact: ExtractedFact) -> ExtractedFactORM:
    """Convert a Pydantic ExtractedFact to an ORM model."""
    return ExtractedFactORM(
        fact_id=fact.fact_id,
        event_id=fact.event_id,
        subject=fact.subject,
        predicate=fact.predicate,
        object=fact.object,
        fact_time=fact.fact_time,
        confidence=fact.confidence,
        raw_quote=fact.raw_quote,
        matched_graph_nodes=fact.matched_graph_nodes,
        extracted_at=fact.extracted_at,
    )


def _orm_to_fact(orm: ExtractedFactORM) -> ExtractedFact:
    """Convert an ORM model to a Pydantic ExtractedFact."""
    return ExtractedFact(
        fact_id=orm.fact_id,
        event_id=orm.event_id,
        subject=orm.subject,
        predicate=orm.predicate,
        object=orm.object,
        fact_time=orm.fact_time,
        confidence=orm.confidence,
        raw_quote=orm.raw_quote,
        matched_graph_nodes=orm.matched_graph_nodes or [],
        extracted_at=orm.extracted_at,
    )


def _hypothesis_to_orm(hyp: Hypothesis) -> HypothesisORM:
    """Convert a Pydantic Hypothesis to an ORM model."""
    return HypothesisORM(
        hypothesis_id=hyp.hypothesis_id,
        title=hyp.title,
        narrative_chain=hyp.narrative_chain,
        hypothesis_type=hyp.hypothesis_type.value,
        status=hyp.status.value,
        confidence=hyp.confidence,
        confidence_history=hyp.confidence_history,
        created_at=hyp.created_at,
        activated_at=hyp.activated_at,
        closed_at=hyp.closed_at,
        time_window_days=hyp.time_window_days,
        key_observations=hyp.key_observations,
        falsification_conditions=hyp.falsification_conditions,
        target_pool=hyp.target_pool,
        related_graph_nodes=hyp.related_graph_nodes,
    )


def _orm_to_hypothesis(orm: HypothesisORM) -> Hypothesis:
    """Convert an ORM model to a Pydantic Hypothesis."""
    return Hypothesis(
        hypothesis_id=orm.hypothesis_id,
        title=orm.title,
        narrative_chain=orm.narrative_chain,
        hypothesis_type=orm.hypothesis_type,
        status=orm.status,
        confidence=orm.confidence,
        confidence_history=orm.confidence_history or [],
        created_at=orm.created_at,
        activated_at=orm.activated_at,
        closed_at=orm.closed_at,
        time_window_days=orm.time_window_days,
        key_observations=orm.key_observations or [],
        falsification_conditions=orm.falsification_conditions or [],
        target_pool=orm.target_pool or [],
        related_graph_nodes=orm.related_graph_nodes or [],
    )


class RawEventRepository:
    """CRUD operations for raw events."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def add(self, event: RawEvent) -> RawEvent:
        """Insert a raw event into the database.

        Args:
            event: The raw event to insert.

        Returns:
            The inserted raw event.
        """
        orm = _raw_event_to_orm(event)
        self._session.add(orm)
        await self._session.commit()
        await self._session.refresh(orm)
        return _orm_to_raw_event(orm)

    async def get_by_event_id(self, event_id: str) -> RawEvent | None:
        """Retrieve a raw event by its event_id.

        Args:
            event_id: The unique event identifier.

        Returns:
            The raw event if found, None otherwise.
        """
        stmt = select(RawEventORM).where(RawEventORM.event_id == event_id)
        result = await self._session.execute(stmt)
        orm = result.scalar_one_or_none()
        return _orm_to_raw_event(orm) if orm else None

    async def list_pending(self, limit: int = 100) -> list[RawEvent]:
        """List raw events with pending processing status.

        Args:
            limit: Maximum number of events to return.

        Returns:
            List of pending raw events.
        """
        stmt = (
            select(RawEventORM)
            .where(RawEventORM.processing_status == "pending")
            .limit(limit)
        )
        result = await self._session.execute(stmt)
        return [_orm_to_raw_event(row) for row in result.scalars().all()]

    async def update_status(self, event_id: str, status: str) -> bool:
        """Update the processing status of a raw event.

        Args:
            event_id: The unique event identifier.
            status: The new processing status.

        Returns:
            True if the event was found and updated, False otherwise.
        """
        stmt = select(RawEventORM).where(RawEventORM.event_id == event_id)
        result = await self._session.execute(stmt)
        orm = result.scalar_one_or_none()
        if orm is None:
            return False
        orm.processing_status = status
        await self._session.commit()
        return True


class ExtractedFactRepository:
    """CRUD operations for extracted facts."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def add(self, fact: ExtractedFact) -> ExtractedFact:
        """Insert an extracted fact into the database.

        Args:
            fact: The extracted fact to insert.

        Returns:
            The inserted extracted fact.
        """
        orm = _fact_to_orm(fact)
        self._session.add(orm)
        await self._session.commit()
        await self._session.refresh(orm)
        return _orm_to_fact(orm)

    async def get_by_fact_id(self, fact_id: str) -> ExtractedFact | None:
        """Retrieve an extracted fact by its fact_id.

        Args:
            fact_id: The unique fact identifier.

        Returns:
            The extracted fact if found, None otherwise.
        """
        stmt = select(ExtractedFactORM).where(ExtractedFactORM.fact_id == fact_id)
        result = await self._session.execute(stmt)
        orm = result.scalar_one_or_none()
        return _orm_to_fact(orm) if orm else None

    async def list_by_event_id(self, event_id: str) -> list[ExtractedFact]:
        """List all facts extracted from a specific event.

        Args:
            event_id: The source event identifier.

        Returns:
            List of extracted facts from the event.
        """
        stmt = select(ExtractedFactORM).where(ExtractedFactORM.event_id == event_id)
        result = await self._session.execute(stmt)
        return [_orm_to_fact(row) for row in result.scalars().all()]


class HypothesisRepository:
    """CRUD operations for hypotheses."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def add(self, hypothesis: Hypothesis) -> Hypothesis:
        """Insert a hypothesis into the database.

        Args:
            hypothesis: The hypothesis to insert.

        Returns:
            The inserted hypothesis.
        """
        orm = _hypothesis_to_orm(hypothesis)
        self._session.add(orm)
        await self._session.commit()
        await self._session.refresh(orm)
        return _orm_to_hypothesis(orm)

    async def get_by_hypothesis_id(self, hypothesis_id: str) -> Hypothesis | None:
        """Retrieve a hypothesis by its hypothesis_id.

        Args:
            hypothesis_id: The unique hypothesis identifier.

        Returns:
            The hypothesis if found, None otherwise.
        """
        stmt = select(HypothesisORM).where(
            HypothesisORM.hypothesis_id == hypothesis_id
        )
        result = await self._session.execute(stmt)
        orm = result.scalar_one_or_none()
        return _orm_to_hypothesis(orm) if orm else None

    async def list_by_status(self, status: str, limit: int = 100) -> list[Hypothesis]:
        """List hypotheses by their status.

        Args:
            status: The hypothesis status to filter by.
            limit: Maximum number of hypotheses to return.

        Returns:
            List of matching hypotheses.
        """
        stmt = (
            select(HypothesisORM).where(HypothesisORM.status == status).limit(limit)
        )
        result = await self._session.execute(stmt)
        return [_orm_to_hypothesis(row) for row in result.scalars().all()]

    async def update_status(
        self,
        hypothesis_id: str,
        status: str,
        closed_at: datetime | None = None,
    ) -> bool:
        """Update the status of a hypothesis.

        Args:
            hypothesis_id: The unique hypothesis identifier.
            status: The new status.
            closed_at: Optional timestamp for when the hypothesis was closed.

        Returns:
            True if updated, False if not found.
        """
        stmt = select(HypothesisORM).where(
            HypothesisORM.hypothesis_id == hypothesis_id
        )
        result = await self._session.execute(stmt)
        orm = result.scalar_one_or_none()
        if orm is None:
            return False
        orm.status = status
        if closed_at is not None:
            orm.closed_at = closed_at
        await self._session.commit()
        return True
