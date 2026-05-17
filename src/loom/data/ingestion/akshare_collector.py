"""akshare-based data collector for A-share market data."""

from datetime import datetime

import akshare as ak
from loguru import logger

from loom.data.ingestion.base import BaseCollector
from loom.data.models.raw_event import RawEvent, SourceType


class AkshareCollector(BaseCollector):
    """Collector that fetches A-share data via akshare.

    Supports:
    - Individual stock news (stock_news_em)
    - Stock announcements (stock_notice_report)
    """

    def __init__(
        self,
        stock_code: str = "600519",
        source_credibility: float = 0.7,
    ) -> None:
        """Initialize the akshare collector.

        Args:
            stock_code: A-share stock code to collect data for.
            source_credibility: Credibility score for akshare-sourced data.
        """
        self._stock_code = stock_code
        self._source_credibility = source_credibility

    async def collect(self) -> list[RawEvent]:
        """Collect news and announcements for the configured stock.

        Returns:
            List of RawEvent objects from akshare.
        """
        events: list[RawEvent] = []
        events.extend(await self._collect_news())
        events.extend(await self._collect_announcements())
        logger.info(
            "akshare collection complete | stock={stock} count={count}",
            stock=self._stock_code,
            count=len(events),
        )
        return events

    async def _collect_news(self) -> list[RawEvent]:
        """Fetch stock news from akshare stock_news_em.

        Returns:
            List of RawEvent objects from news.
        """
        try:
            df = ak.stock_news_em(symbol=self._stock_code)
        except Exception as e:
            logger.error(
                "Failed to collect news | stock={stock} error={error}",
                stock=self._stock_code,
                error=str(e),
            )
            return []

        events: list[RawEvent] = []
        for _, row in df.iterrows():
            published_at = self._parse_datetime(row.get("发布时间"))
            event = RawEvent(
                source_type=SourceType.NEWS,
                source_url=str(row.get("新闻链接", "")),
                source_credibility=self._source_credibility,
                raw_content=str(row.get("新闻内容", "")),
                raw_title=str(row.get("新闻标题", "")),
                published_at=published_at,
                metadata={
                    "stock_code": self._stock_code,
                    "source_name": str(row.get("文章来源", "")),
                    "keyword": str(row.get("关键词", "")),
                },
            )
            events.append(event)
        return events

    async def _collect_announcements(self, date: str | None = None) -> list[RawEvent]:
        """Fetch stock announcements from akshare stock_notice_report.

        Args:
            date: Date string in YYYYMMDD format. Defaults to today.

        Returns:
            List of RawEvent objects from announcements.
        """
        if date is None:
            date = datetime.now().strftime("%Y%m%d")

        try:
            df = ak.stock_notice_report(symbol="全部", date=date)
        except Exception as e:
            logger.error(
                "Failed to collect announcements | date={date} error={error}",
                date=date,
                error=str(e),
            )
            return []

        # Filter for the target stock if possible
        events: list[RawEvent] = []
        for _, row in df.iterrows():
            code = str(row.get("股票代码", ""))
            if self._stock_code and code != self._stock_code:
                continue

            event = RawEvent(
                source_type=SourceType.ANNOUNCEMENT,
                source_url=str(row.get("公告链接", "")),
                source_credibility=self._source_credibility,
                raw_content=str(row.get("公告内容", str(row.get("公告标题", "")))),
                raw_title=str(row.get("公告标题", "")),
                published_at=self._parse_datetime(row.get("公告日期")),
                metadata={
                    "stock_code": code,
                    "notice_type": str(row.get("公告类型", "")),
                },
            )
            events.append(event)
        return events

    @staticmethod
    def _parse_datetime(value: object) -> datetime | None:
        """Parse a datetime from various formats.

        Args:
            value: The value to parse.

        Returns:
            Parsed datetime or None if parsing fails.
        """
        if value is None:
            return None
        if isinstance(value, datetime):
            return value
        s = str(value).strip()
        if not s:
            return None
        for fmt in (
            "%Y-%m-%d %H:%M:%S",
            "%Y-%m-%d %H:%M",
            "%Y-%m-%d",
            "%Y%m%d",
        ):
            try:
                return datetime.strptime(s, fmt)
            except ValueError:
                continue
        return None
