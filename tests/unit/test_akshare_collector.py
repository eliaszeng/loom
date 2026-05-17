"""Tests for akshare collector (mocked)."""

from datetime import datetime
from unittest.mock import patch

import pandas as pd
import pytest

from loom.data.ingestion.akshare_collector import AkshareCollector
from loom.data.models.raw_event import SourceType


@pytest.fixture
def sample_news_df() -> pd.DataFrame:
    """Sample DataFrame mimicking akshare stock_news_em output."""
    return pd.DataFrame(
        {
            "关键词": ["600519", "600519"],
            "新闻标题": ["茅台Q1营收增长48%", "茅台宣布扩产计划"],
            "新闻内容": [
                "贵州茅台一季度营收同比增长48%，净利润超预期。",
                "贵州茅台宣布未来三年产能扩张计划，预计新增产能30%。",
            ],
            "发布时间": ["2026-05-10 09:30:00", "2026-05-09 14:00:00"],
            "文章来源": ["东方财富", "证券时报"],
            "新闻链接": [
                "http://finance.eastmoney.com/a/20260510001",
                "http://finance.eastmoney.com/a/20260509002",
            ],
        }
    )


@pytest.fixture
def sample_notice_df() -> pd.DataFrame:
    """Sample DataFrame mimicking akshare stock_notice_report output."""
    return pd.DataFrame(
        {
            "股票代码": ["600519", "000001"],
            "公告标题": ["2026年第一季度报告", "关于分红的公告"],
            "公告内容": ["报告期内公司实现营收...", "公司拟每10股派发现金..."],
            "公告日期": ["2026-05-10", "2026-05-10"],
            "公告类型": ["财务报告", "重大事项"],
            "公告链接": [
                "http://data.eastmoney.com/notices/1",
                "http://data.eastmoney.com/notices/2",
            ],
        }
    )


class TestAkshareCollector:
    """Tests for AkshareCollector with mocked akshare APIs."""

    async def test_collect_news(
        self, sample_news_df: pd.DataFrame, sample_notice_df: pd.DataFrame
    ) -> None:
        """Collector returns correctly formatted RawEvents from news."""
        with (
            patch(
                "loom.data.ingestion.akshare_collector.ak.stock_news_em",
                return_value=sample_news_df,
            ),
            patch(
                "loom.data.ingestion.akshare_collector.ak.stock_notice_report",
                return_value=sample_notice_df,
            ),
        ):
            collector = AkshareCollector(stock_code="600519")
            events = await collector.collect()

        assert len(events) >= 2  # 2 news + filtered announcements

        news_events = [e for e in events if e.source_type == SourceType.NEWS]
        assert len(news_events) == 2

        first = news_events[0]
        assert first.raw_title == "茅台Q1营收增长48%"
        assert "营收同比增长48%" in first.raw_content
        assert first.source_credibility == 0.7
        assert first.metadata["stock_code"] == "600519"
        assert first.metadata["source_name"] == "东方财富"
        assert first.published_at is not None

    async def test_collect_announcements_filtered(
        self, sample_news_df: pd.DataFrame, sample_notice_df: pd.DataFrame
    ) -> None:
        """Announcements are filtered by stock_code."""
        with (
            patch(
                "loom.data.ingestion.akshare_collector.ak.stock_news_em",
                return_value=sample_news_df,
            ),
            patch(
                "loom.data.ingestion.akshare_collector.ak.stock_notice_report",
                return_value=sample_notice_df,
            ),
        ):
            collector = AkshareCollector(stock_code="600519")
            events = await collector.collect()

        announcement_events = [
            e for e in events if e.source_type == SourceType.ANNOUNCEMENT
        ]
        # Only 600519 announcements should be included, not 000001
        assert len(announcement_events) == 1
        assert announcement_events[0].raw_title == "2026年第一季度报告"

    async def test_collect_news_error_returns_empty(
        self, sample_notice_df: pd.DataFrame
    ) -> None:
        """News collection returns empty list on API error."""
        with (
            patch(
                "loom.data.ingestion.akshare_collector.ak.stock_news_em",
                side_effect=Exception("API error"),
            ),
            patch(
                "loom.data.ingestion.akshare_collector.ak.stock_notice_report",
                return_value=sample_notice_df,
            ),
        ):
            collector = AkshareCollector(stock_code="600519")
            events = await collector.collect()

        # Should still have announcements
        assert all(e.source_type == SourceType.ANNOUNCEMENT for e in events)

    async def test_collect_notice_error_returns_empty(
        self, sample_news_df: pd.DataFrame
    ) -> None:
        """Announcement collection returns empty list on API error."""
        with (
            patch(
                "loom.data.ingestion.akshare_collector.ak.stock_news_em",
                return_value=sample_news_df,
            ),
            patch(
                "loom.data.ingestion.akshare_collector.ak.stock_notice_report",
                side_effect=Exception("API error"),
            ),
        ):
            collector = AkshareCollector(stock_code="600519")
            events = await collector.collect()

        # Should still have news
        assert all(e.source_type == SourceType.NEWS for e in events)

    async def test_custom_credibility(
        self, sample_news_df: pd.DataFrame, sample_notice_df: pd.DataFrame
    ) -> None:
        """Custom source_credibility is applied to all events."""
        with (
            patch(
                "loom.data.ingestion.akshare_collector.ak.stock_news_em",
                return_value=sample_news_df,
            ),
            patch(
                "loom.data.ingestion.akshare_collector.ak.stock_notice_report",
                return_value=sample_notice_df,
            ),
        ):
            collector = AkshareCollector(stock_code="600519", source_credibility=0.9)
            events = await collector.collect()

        assert all(e.source_credibility == 0.9 for e in events)

    def test_parse_datetime_formats(self) -> None:
        """_parse_datetime handles various date formats."""
        assert AkshareCollector._parse_datetime("2026-05-10 09:30:00") == datetime(
            2026, 5, 10, 9, 30, 0
        )
        assert AkshareCollector._parse_datetime("2026-05-10") == datetime(2026, 5, 10)
        assert AkshareCollector._parse_datetime("20260510") == datetime(2026, 5, 10)
        assert AkshareCollector._parse_datetime(None) is None
        assert AkshareCollector._parse_datetime("") is None

    async def test_empty_dataframe(
        self, sample_notice_df: pd.DataFrame
    ) -> None:
        """Collector handles empty news DataFrame gracefully."""
        empty_df = pd.DataFrame(
            columns=["关键词", "新闻标题", "新闻内容", "发布时间", "文章来源", "新闻链接"]
        )
        with (
            patch(
                "loom.data.ingestion.akshare_collector.ak.stock_news_em",
                return_value=empty_df,
            ),
            patch(
                "loom.data.ingestion.akshare_collector.ak.stock_notice_report",
                return_value=sample_notice_df,
            ),
        ):
            collector = AkshareCollector(stock_code="600519")
            events = await collector.collect()

        assert all(e.source_type == SourceType.ANNOUNCEMENT for e in events)
