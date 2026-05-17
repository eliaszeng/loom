"""Tests for ImportanceScorer."""

import pytest

from loom.data.models.raw_event import RawEvent, SourceType
from loom.data.scorer import (
    THRESHOLD_HIGH,
    THRESHOLD_LOW,
    ImportanceScorer,
)


def _make_event(
    source_type: SourceType = SourceType.NEWS,
    credibility: float = 0.5,
    content: str = "Some content",
    title: str = "Title",
) -> RawEvent:
    """Helper to create a RawEvent for testing."""
    return RawEvent(
        source_type=source_type,
        source_credibility=credibility,
        raw_content=content,
        raw_title=title,
    )


class TestImportanceScorer:
    """Tests for ImportanceScorer scoring logic."""

    def test_basic_score_formula(self) -> None:
        """Score follows the formula: credibility*0.3 + type_weight + numeric_density."""
        scorer = ImportanceScorer()
        event = _make_event(
            source_type=SourceType.NEWS,
            credibility=0.8,
            content="Plain text without numbers",
        )
        score = scorer.score(event)
        # credibility*0.3 + news_weight(0.10) + numeric_density(~0) = 0.24 + 0.10 = 0.34
        assert 0.3 <= score <= 0.4

    def test_high_credibility_announcement(self) -> None:
        """High-credibility announcement scores above THRESHOLD_HIGH."""
        scorer = ImportanceScorer()
        event = _make_event(
            source_type=SourceType.ANNOUNCEMENT,
            credibility=1.0,
            content="公司营收增长48%，净利润达到100亿元",
            title="贵州茅台公告",
        )
        score = scorer.score(event)
        # 1.0*0.3 + 0.25 + numeric_density(~0.12) = 0.67
        assert score >= THRESHOLD_HIGH

    def test_low_credibility_news(self) -> None:
        """Low-credibility news scores below THRESHOLD_LOW."""
        scorer = ImportanceScorer()
        event = _make_event(
            source_type=SourceType.NEWS,
            credibility=0.1,
            content="Some general news without specifics",
        )
        score = scorer.score(event)
        # 0.1*0.3 + 0.10 + 0 = 0.13
        assert score < THRESHOLD_LOW

    def test_watchlist_match_bonus(self) -> None:
        """Events matching watchlist entities get +0.3 bonus."""
        scorer = ImportanceScorer(watchlist=["贵州茅台", "600519"])
        event = _make_event(
            content="贵州茅台发布2026年第一季度报告",
            credibility=0.5,
            source_type=SourceType.NEWS,
        )
        score_without = ImportanceScorer().score(event)
        score_with = scorer.score(event)
        assert score_with - score_without == pytest.approx(0.3, abs=0.01)

    def test_watchlist_no_match(self) -> None:
        """Events not matching watchlist get no bonus."""
        scorer = ImportanceScorer(watchlist=["比亚迪"])
        event = _make_event(content="贵州茅台发布公告", credibility=0.5)
        score = scorer.score(event)
        # No watchlist match, so just credibility*0.3 + type_weight
        assert score == pytest.approx(0.5 * 0.3 + 0.10, abs=0.05)

    def test_empty_watchlist(self) -> None:
        """Empty watchlist means no entity bonus."""
        scorer = ImportanceScorer(watchlist=[])
        event = _make_event(content="任何内容", credibility=0.5)
        score = scorer.score(event)
        assert score < 0.5

    def test_numeric_density_bonus(self) -> None:
        """Content with many numbers gets numeric density bonus."""
        scorer = ImportanceScorer()
        event = _make_event(
            content="营收100亿增长48%利润率30%毛利65%市盈率25倍",
            credibility=0.5,
            source_type=SourceType.NEWS,
        )
        score = scorer.score(event)
        # Should be higher than a plain text event
        plain_event = _make_event(content="没有数字的普通文本", credibility=0.5)
        plain_score = scorer.score(plain_event)
        assert score > plain_score

    def test_numeric_density_capped_at_015(self) -> None:
        """Numeric density bonus is capped at 0.15."""
        scorer = ImportanceScorer()
        # Extreme numeric content
        event = _make_event(
            content="1234567890" * 10,
            credibility=0.5,
            source_type=SourceType.NEWS,
        )
        score = scorer.score(event)
        # Max possible: 0.5*0.3 + 0.10 + 0.15 = 0.40
        assert score <= 0.5

    def test_score_never_exceeds_one(self) -> None:
        """Score is capped at 1.0."""
        scorer = ImportanceScorer(watchlist=["A"])
        event = _make_event(
            source_type=SourceType.ANNOUNCEMENT,
            credibility=1.0,
            content="A 营收100亿增长48%利润30亿",
        )
        score = scorer.score(event)
        assert score <= 1.0

    def test_all_source_types(self) -> None:
        """All source types produce valid scores."""
        scorer = ImportanceScorer()
        for stype in SourceType:
            event = _make_event(source_type=stype, credibility=0.5)
            score = scorer.score(event)
            assert 0.0 <= score <= 1.0

    def test_source_type_weight_ordering(self) -> None:
        """Announcement > policy > research/overseas > news for same credibility."""
        scorer = ImportanceScorer()
        base_args = {"credibility": 0.5, "content": "plain text"}
        scores = {}
        for stype in SourceType:
            event = _make_event(source_type=stype, **base_args)
            scores[stype] = scorer.score(event)

        assert scores[SourceType.ANNOUNCEMENT] > scores[SourceType.POLICY]
        assert scores[SourceType.POLICY] > scores[SourceType.RESEARCH]
        assert scores[SourceType.RESEARCH] > scores[SourceType.NEWS]

    def test_threshold_constants(self) -> None:
        """Threshold constants have expected values."""
        assert THRESHOLD_HIGH == 0.6
        assert THRESHOLD_LOW == 0.3
