"""Tests for Pydantic data models."""

from datetime import datetime

import pytest
from pydantic import ValidationError

from loom.data.models import (
    AuditRecord,
    ExtractedFact,
    Hypothesis,
    HypothesisSignal,
    HypothesisStatus,
    HypothesisType,
    ProcessingStatus,
    RawEvent,
    SourceType,
)


# ── RawEvent ──────────────────────────────────────────────────────────────


class TestRawEvent:
    """Tests for RawEvent model."""

    def test_create_with_required_fields(self) -> None:
        """RawEvent can be created with only required fields."""
        event = RawEvent(
            source_type=SourceType.NEWS,
            raw_content="Some raw content",
            source_credibility=0.8,
        )
        assert event.source_type == SourceType.NEWS
        assert event.raw_content == "Some raw content"
        assert event.source_credibility == 0.8
        assert event.event_id  # auto-generated
        assert event.processing_status == ProcessingStatus.PENDING
        assert event.source_url == ""
        assert event.raw_title == ""
        assert event.metadata == {}
        assert event.published_at is None

    def test_create_with_all_fields(self) -> None:
        """RawEvent can be created with all fields specified."""
        now = datetime(2025, 1, 15, 10, 30, 0)
        event = RawEvent(
            event_id="custom-id",
            source_type=SourceType.ANNOUNCEMENT,
            source_url="https://example.com/news",
            source_credibility=0.9,
            raw_content="Full content here",
            raw_title="Title",
            published_at=now,
            ingested_at=now,
            processing_status=ProcessingStatus.SCOUT_DONE,
            metadata={"stock_code": "600519"},
        )
        assert event.event_id == "custom-id"
        assert event.source_type == SourceType.ANNOUNCEMENT
        assert event.published_at == now
        assert event.processing_status == ProcessingStatus.SCOUT_DONE
        assert event.metadata == {"stock_code": "600519"}

    def test_missing_required_fields(self) -> None:
        """RawEvent raises ValidationError when required fields are missing."""
        with pytest.raises(ValidationError):
            RawEvent(source_type=SourceType.NEWS)  # missing raw_content

        with pytest.raises(ValidationError):
            RawEvent(raw_content="content")  # missing source_type

        with pytest.raises(ValidationError):
            RawEvent()  # missing both

    def test_invalid_source_credibility(self) -> None:
        """RawEvent rejects source_credibility outside [0, 1]."""
        with pytest.raises(ValidationError):
            RawEvent(
                source_type=SourceType.NEWS,
                raw_content="content",
                source_credibility=1.5,
            )
        with pytest.raises(ValidationError):
            RawEvent(
                source_type=SourceType.NEWS,
                raw_content="content",
                source_credibility=-0.1,
            )

    def test_invalid_source_type(self) -> None:
        """RawEvent rejects unknown source_type values."""
        with pytest.raises(ValidationError):
            RawEvent(
                source_type="invalid_type",
                raw_content="content",
                source_credibility=0.5,
            )

    def test_serialization_roundtrip(self) -> None:
        """RawEvent survives JSON serialization and deserialization."""
        event = RawEvent(
            source_type=SourceType.POLICY,
            raw_content="Policy content",
            source_credibility=0.7,
        )
        data = event.model_dump()
        restored = RawEvent.model_validate(data)
        assert restored.event_id == event.event_id
        assert restored.source_type == event.source_type
        assert restored.raw_content == event.raw_content

    def test_default_processing_status(self) -> None:
        """New RawEvent defaults to PENDING status."""
        event = RawEvent(
            source_type=SourceType.RESEARCH,
            raw_content="content",
            source_credibility=0.5,
        )
        assert event.processing_status == ProcessingStatus.PENDING


# ── ExtractedFact ─────────────────────────────────────────────────────────


class TestExtractedFact:
    """Tests for ExtractedFact model."""

    def test_create_with_required_fields(self) -> None:
        """ExtractedFact can be created with required fields."""
        fact = ExtractedFact(
            event_id="evt-1",
            subject="贵州茅台",
            predicate="营收同比",
            object="增长48%",
            confidence=0.95,
            raw_quote="公司营收同比增长48%",
        )
        assert fact.event_id == "evt-1"
        assert fact.subject == "贵州茅台"
        assert fact.fact_id  # auto-generated
        assert fact.fact_time is None
        assert fact.matched_graph_nodes == []

    def test_missing_required_fields(self) -> None:
        """ExtractedFact raises ValidationError when required fields are missing."""
        with pytest.raises(ValidationError):
            ExtractedFact(event_id="evt-1")  # missing subject, predicate, etc.

    def test_invalid_confidence(self) -> None:
        """ExtractedFact rejects confidence outside [0, 1]."""
        with pytest.raises(ValidationError):
            ExtractedFact(
                event_id="evt-1",
                subject="A",
                predicate="B",
                object="C",
                confidence=1.1,
                raw_quote="quote",
            )

    def test_matched_graph_nodes_default(self) -> None:
        """ExtractedFact defaults matched_graph_nodes to empty list."""
        fact = ExtractedFact(
            event_id="evt-1",
            subject="A",
            predicate="B",
            object="C",
            confidence=0.8,
            raw_quote="q",
        )
        assert fact.matched_graph_nodes == []
        assert isinstance(fact.matched_graph_nodes, list)


# ── Hypothesis ────────────────────────────────────────────────────────────


class TestHypothesis:
    """Tests for Hypothesis model."""

    def test_create_with_required_fields(self) -> None:
        """Hypothesis can be created with required fields."""
        hyp = Hypothesis(
            title="茅台产能扩张",
            narrative_chain="茅台宣布扩产 → 产能提升 → 营收增长",
            hypothesis_type=HypothesisType.FUNDAMENTAL,
            confidence=0.7,
            time_window_days=90,
        )
        assert hyp.title == "茅台产能扩张"
        assert hyp.status == HypothesisStatus.OBSERVING
        assert hyp.hypothesis_id  # auto-generated
        assert hyp.activated_at is None
        assert hyp.closed_at is None
        assert hyp.key_observations == []
        assert hyp.falsification_conditions == []
        assert hyp.target_pool == []
        assert hyp.related_graph_nodes == []

    def test_invalid_confidence(self) -> None:
        """Hypothesis rejects confidence outside [0, 1]."""
        with pytest.raises(ValidationError):
            Hypothesis(
                title="T",
                narrative_chain="N",
                hypothesis_type=HypothesisType.SPECULATIVE,
                confidence=2.0,
                time_window_days=30,
            )

    def test_invalid_time_window(self) -> None:
        """Hypothesis rejects time_window_days <= 0."""
        with pytest.raises(ValidationError):
            Hypothesis(
                title="T",
                narrative_chain="N",
                hypothesis_type=HypothesisType.MACRO,
                confidence=0.5,
                time_window_days=0,
            )

    def test_all_status_values(self) -> None:
        """All HypothesisStatus values are accepted."""
        for status in HypothesisStatus:
            hyp = Hypothesis(
                title="T",
                narrative_chain="N",
                hypothesis_type=HypothesisType.EVENT_DRIVEN,
                status=status,
                confidence=0.5,
                time_window_days=30,
            )
            assert hyp.status == status

    def test_all_type_values(self) -> None:
        """All HypothesisType values are accepted."""
        for htype in HypothesisType:
            hyp = Hypothesis(
                title="T",
                narrative_chain="N",
                hypothesis_type=htype,
                confidence=0.5,
                time_window_days=30,
            )
            assert hyp.hypothesis_type == htype


# ── HypothesisSignal ──────────────────────────────────────────────────────


class TestHypothesisSignal:
    """Tests for HypothesisSignal model."""

    def test_create_with_required_fields(self) -> None:
        """HypothesisSignal can be created with required fields."""
        signal = HypothesisSignal(
            hypothesis_id="hyp-1",
            fact_id="fact-1",
            direction=0.8,
            strength=0.6,
        )
        assert signal.hypothesis_id == "hyp-1"
        assert signal.fact_id == "fact-1"
        assert signal.signal_id  # auto-generated
        assert signal.reasoning == ""

    def test_invalid_direction(self) -> None:
        """HypothesisSignal rejects direction outside [-1, 1]."""
        with pytest.raises(ValidationError):
            HypothesisSignal(
                hypothesis_id="h",
                fact_id="f",
                direction=1.5,
                strength=0.5,
            )

    def test_invalid_strength(self) -> None:
        """HypothesisSignal rejects strength outside [0, 1]."""
        with pytest.raises(ValidationError):
            HypothesisSignal(
                hypothesis_id="h",
                fact_id="f",
                direction=0.5,
                strength=-0.1,
            )


# ── AuditRecord ───────────────────────────────────────────────────────────


class TestAuditRecord:
    """Tests for AuditRecord model."""

    def test_create_with_required_fields(self) -> None:
        """AuditRecord can be created with required fields."""
        record = AuditRecord(
            agent_name="scout",
            action="extract_facts",
        )
        assert record.agent_name == "scout"
        assert record.action == "extract_facts"
        assert record.record_id  # auto-generated
        assert record.target_id == ""
        assert record.target_type == ""
        assert record.details == {}
        assert record.trace_id == ""

    def test_create_with_all_fields(self) -> None:
        """AuditRecord can be created with all fields."""
        record = AuditRecord(
            record_id="audit-1",
            agent_name="scout",
            action="extract_facts",
            target_id="evt-1",
            target_type="raw_event",
            details={"num_facts": 3},
            trace_id="trace-abc",
        )
        assert record.record_id == "audit-1"
        assert record.details == {"num_facts": 3}


# ── Enum Tests ────────────────────────────────────────────────────────────


class TestEnums:
    """Tests for enum types."""

    def test_source_type_values(self) -> None:
        """SourceType has all expected values."""
        assert set(SourceType) == {
            SourceType.ANNOUNCEMENT,
            SourceType.NEWS,
            SourceType.RESEARCH,
            SourceType.POLICY,
            SourceType.OVERSEAS,
        }

    def test_processing_status_values(self) -> None:
        """ProcessingStatus has all expected values."""
        assert set(ProcessingStatus) == {
            ProcessingStatus.PENDING,
            ProcessingStatus.SCOUT_DONE,
            ProcessingStatus.ANALYST_DONE,
            ProcessingStatus.ARCHIVED,
        }

    def test_hypothesis_status_values(self) -> None:
        """HypothesisStatus has all expected values."""
        assert set(HypothesisStatus) == {
            HypothesisStatus.OBSERVING,
            HypothesisStatus.ACTIVE,
            HypothesisStatus.FALSIFIED,
            HypothesisStatus.EXPIRED,
            HypothesisStatus.FULFILLED,
        }

    def test_hypothesis_type_values(self) -> None:
        """HypothesisType has all expected values."""
        assert set(HypothesisType) == {
            HypothesisType.FUNDAMENTAL,
            HypothesisType.SPECULATIVE,
            HypothesisType.MACRO,
            HypothesisType.EVENT_DRIVEN,
        }
