"""Tests for database connection, ORM models, and repositories."""

from datetime import UTC, datetime

import pytest
import pytest_asyncio
from sqlalchemy.ext.asyncio import AsyncSession

from loom.data.db.connection import Database
from loom.data.db.repositories import (
    ExtractedFactRepository,
    HypothesisRepository,
    RawEventRepository,
)
from loom.data.models.audit_record import AuditRecord
from loom.data.models.extracted_fact import ExtractedFact
from loom.data.models.hypothesis import Hypothesis, HypothesisStatus, HypothesisType
from loom.data.models.raw_event import ProcessingStatus, RawEvent, SourceType


@pytest_asyncio.fixture
async def db():
    """Create an in-memory SQLite database for testing."""
    database = Database("sqlite+aiosqlite://")
    await database.init_db()
    yield database
    await database.close()


@pytest_asyncio.fixture
async def session(db: Database):
    """Get a database session for testing."""
    async for s in db.get_session():
        yield s


# ── Database Connection ───────────────────────────────────────────────────


class TestDatabase:
    """Tests for Database connection management."""

    async def test_init_db_creates_tables(self, db: Database) -> None:
        """init_db creates all tables without error."""
        # If we get here without exception, tables were created
        async for session in db.get_session():
            assert isinstance(session, AsyncSession)

    async def test_get_session_yields_session(self, db: Database) -> None:
        """get_session yields a usable AsyncSession."""
        async for session in db.get_session():
            result = await session.execute(
                __import__("sqlalchemy").text("SELECT 1")
            )
            assert result.scalar() == 1


# ── RawEventRepository ────────────────────────────────────────────────────


class TestRawEventRepository:
    """Tests for RawEventRepository CRUD operations."""

    async def test_add_and_get(self, session: AsyncSession) -> None:
        """Can add a raw event and retrieve it by event_id."""
        repo = RawEventRepository(session)
        event = RawEvent(
            source_type=SourceType.NEWS,
            raw_content="Test content",
            source_credibility=0.8,
            raw_title="Test Title",
        )
        saved = await repo.add(event)
        assert saved.event_id == event.event_id

        retrieved = await repo.get_by_event_id(event.event_id)
        assert retrieved is not None
        assert retrieved.raw_content == "Test content"
        assert retrieved.source_type == SourceType.NEWS
        assert retrieved.source_credibility == 0.8

    async def test_get_nonexistent(self, session: AsyncSession) -> None:
        """Returns None for a non-existent event_id."""
        repo = RawEventRepository(session)
        result = await repo.get_by_event_id("nonexistent-id")
        assert result is None

    async def test_list_pending(self, session: AsyncSession) -> None:
        """Lists only events with pending status."""
        repo = RawEventRepository(session)
        event1 = RawEvent(
            source_type=SourceType.NEWS,
            raw_content="content1",
            source_credibility=0.5,
        )
        event2 = RawEvent(
            source_type=SourceType.ANNOUNCEMENT,
            raw_content="content2",
            source_credibility=0.7,
            processing_status=ProcessingStatus.SCOUT_DONE,
        )
        await repo.add(event1)
        await repo.add(event2)

        pending = await repo.list_pending()
        assert len(pending) == 1
        assert pending[0].event_id == event1.event_id

    async def test_update_status(self, session: AsyncSession) -> None:
        """Can update the processing status of an event."""
        repo = RawEventRepository(session)
        event = RawEvent(
            source_type=SourceType.NEWS,
            raw_content="content",
            source_credibility=0.5,
        )
        await repo.add(event)

        updated = await repo.update_status(event.event_id, "scout_done")
        assert updated is True

        retrieved = await repo.get_by_event_id(event.event_id)
        assert retrieved is not None
        assert retrieved.processing_status == ProcessingStatus.SCOUT_DONE

    async def test_update_status_nonexistent(self, session: AsyncSession) -> None:
        """Returns False when updating a non-existent event."""
        repo = RawEventRepository(session)
        updated = await repo.update_status("nonexistent", "scout_done")
        assert updated is False

    async def test_metadata_roundtrip(self, session: AsyncSession) -> None:
        """Metadata dict survives database roundtrip."""
        repo = RawEventRepository(session)
        event = RawEvent(
            source_type=SourceType.NEWS,
            raw_content="content",
            source_credibility=0.5,
            metadata={"stock_code": "600519", "tags": ["earnings"]},
        )
        await repo.add(event)

        retrieved = await repo.get_by_event_id(event.event_id)
        assert retrieved is not None
        assert retrieved.metadata == {"stock_code": "600519", "tags": ["earnings"]}


# ── ExtractedFactRepository ───────────────────────────────────────────────


class TestExtractedFactRepository:
    """Tests for ExtractedFactRepository CRUD operations."""

    async def test_add_and_get(self, session: AsyncSession) -> None:
        """Can add a fact and retrieve it by fact_id."""
        repo = ExtractedFactRepository(session)
        fact = ExtractedFact(
            event_id="evt-1",
            subject="贵州茅台",
            predicate="营收同比",
            object="增长48%",
            confidence=0.95,
            raw_quote="公司营收同比增长48%",
        )
        saved = await repo.add(fact)
        assert saved.fact_id == fact.fact_id

        retrieved = await repo.get_by_fact_id(fact.fact_id)
        assert retrieved is not None
        assert retrieved.subject == "贵州茅台"

    async def test_list_by_event_id(self, session: AsyncSession) -> None:
        """Can list all facts from a specific event."""
        repo = ExtractedFactRepository(session)
        fact1 = ExtractedFact(
            event_id="evt-1",
            subject="A",
            predicate="B",
            object="C",
            confidence=0.8,
            raw_quote="q1",
        )
        fact2 = ExtractedFact(
            event_id="evt-1",
            subject="D",
            predicate="E",
            object="F",
            confidence=0.7,
            raw_quote="q2",
        )
        fact3 = ExtractedFact(
            event_id="evt-2",
            subject="G",
            predicate="H",
            object="I",
            confidence=0.6,
            raw_quote="q3",
        )
        await repo.add(fact1)
        await repo.add(fact2)
        await repo.add(fact3)

        facts = await repo.list_by_event_id("evt-1")
        assert len(facts) == 2
        subjects = {f.subject for f in facts}
        assert subjects == {"A", "D"}


# ── HypothesisRepository ─────────────────────────────────────────────────


class TestHypothesisRepository:
    """Tests for HypothesisRepository CRUD operations."""

    async def test_add_and_get(self, session: AsyncSession) -> None:
        """Can add a hypothesis and retrieve it."""
        repo = HypothesisRepository(session)
        hyp = Hypothesis(
            title="Test Hypothesis",
            narrative_chain="A → B → C",
            hypothesis_type=HypothesisType.FUNDAMENTAL,
            confidence=0.7,
            time_window_days=90,
        )
        saved = await repo.add(hyp)
        assert saved.hypothesis_id == hyp.hypothesis_id

        retrieved = await repo.get_by_hypothesis_id(hyp.hypothesis_id)
        assert retrieved is not None
        assert retrieved.title == "Test Hypothesis"

    async def test_list_by_status(self, session: AsyncSession) -> None:
        """Can list hypotheses filtered by status."""
        repo = HypothesisRepository(session)
        hyp1 = Hypothesis(
            title="H1",
            narrative_chain="chain1",
            hypothesis_type=HypothesisType.FUNDAMENTAL,
            confidence=0.7,
            time_window_days=30,
        )
        hyp2 = Hypothesis(
            title="H2",
            narrative_chain="chain2",
            hypothesis_type=HypothesisType.SPECULATIVE,
            status=HypothesisStatus.ACTIVE,
            confidence=0.8,
            time_window_days=60,
        )
        await repo.add(hyp1)
        await repo.add(hyp2)

        observing = await repo.list_by_status("observing")
        assert len(observing) == 1
        assert observing[0].title == "H1"

        active = await repo.list_by_status("active")
        assert len(active) == 1
        assert active[0].title == "H2"

    async def test_update_status(self, session: AsyncSession) -> None:
        """Can update hypothesis status."""
        repo = HypothesisRepository(session)
        hyp = Hypothesis(
            title="Test",
            narrative_chain="chain",
            hypothesis_type=HypothesisType.MACRO,
            confidence=0.5,
            time_window_days=30,
        )
        await repo.add(hyp)

        now = datetime.now(UTC)
        updated = await repo.update_status(hyp.hypothesis_id, "falsified", closed_at=now)
        assert updated is True

        retrieved = await repo.get_by_hypothesis_id(hyp.hypothesis_id)
        assert retrieved is not None
        assert retrieved.status == HypothesisStatus.FALSIFIED
        assert retrieved.closed_at is not None

    async def test_update_status_nonexistent(self, session: AsyncSession) -> None:
        """Returns False when updating a non-existent hypothesis."""
        repo = HypothesisRepository(session)
        updated = await repo.update_status("nonexistent", "active")
        assert updated is False
