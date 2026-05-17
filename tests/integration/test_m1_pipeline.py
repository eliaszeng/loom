"""Integration test for M1 pipeline: collect → store → score → extract."""

import json
from unittest.mock import AsyncMock, patch

import pandas as pd
import pytest
import pytest_asyncio

from loom.api.claude_client import ClaudeResponse
from loom.agents.scout import ScoutAgent, ScoutInput
from loom.data.db.connection import Database
from loom.data.db.repositories import (
    ExtractedFactRepository,
    RawEventRepository,
)
from loom.data.ingestion.akshare_collector import AkshareCollector
from loom.data.models.raw_event import SourceType
from loom.data.scorer import THRESHOLD_HIGH, ImportanceScorer


@pytest_asyncio.fixture
async def db():
    """Create an in-memory SQLite database."""
    database = Database("sqlite+aiosqlite://")
    await database.init_db()
    yield database
    await database.close()


@pytest.fixture
def sample_news_df() -> pd.DataFrame:
    """Sample news DataFrame."""
    return pd.DataFrame(
        {
            "关键词": ["600519"],
            "新闻标题": ["贵州茅台Q1营收同比增长48%"],
            "新闻内容": [
                "贵州茅台发布2026年第一季度报告，营收同比增长48%，净利润达到200亿元。"
                "公司宣布未来三年产能扩张计划，预计新增产能30%。"
            ],
            "发布时间": ["2026-05-10 09:30:00"],
            "文章来源": ["东方财富"],
            "新闻链接": ["http://finance.eastmoney.com/a/20260510001"],
        }
    )


@pytest.fixture
def sample_notice_df() -> pd.DataFrame:
    """Sample announcement DataFrame."""
    return pd.DataFrame(
        columns=[
            "股票代码",
            "公告标题",
            "公告内容",
            "公告日期",
            "公告类型",
            "公告链接",
        ]
    )


MOCK_FACTS = json.dumps(
    [
        {
            "subject": "贵州茅台",
            "predicate": "营收同比",
            "object": "增长48%",
            "raw_quote": "营收同比增长48%",
            "confidence": 0.95,
            "matched_graph_nodes": ["贵州茅台"],
        },
        {
            "subject": "贵州茅台",
            "predicate": "净利润",
            "object": "200亿元",
            "raw_quote": "净利润达到200亿元",
            "confidence": 0.9,
            "matched_graph_nodes": ["贵州茅台"],
        },
    ]
)


@pytest.mark.integration
class TestM1Pipeline:
    """Integration tests for the full M1 pipeline."""

    async def test_full_pipeline(
        self, db, sample_news_df, sample_notice_df, mock_settings
    ) -> None:
        """Full pipeline: collect → store → score → extract facts."""
        # Step 1: Collect events via mock akshare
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

        assert len(events) >= 1

        # Step 2: Store events in database
        async for session in db.get_session():
            repo = RawEventRepository(session)
            saved_events = []
            for event in events:
                saved = await repo.add(event)
                saved_events.append(saved)

        assert len(saved_events) >= 1

        # Step 3: Score importance
        scorer = ImportanceScorer(watchlist=["茅台", "600519", "贵州茅台"])
        scores = [(e, scorer.score(e)) for e in saved_events]
        high_priority = [(e, s) for e, s in scores if s >= THRESHOLD_HIGH]

        assert len(high_priority) >= 1, "At least one event should score above threshold"

        # Step 4: Extract facts with Scout (mocked)
        mock_response = ClaudeResponse(
            content=MOCK_FACTS,
            model="test-model",
            input_tokens=100,
            output_tokens=200,
            trace_id="test-trace",
        )

        agent = ScoutAgent(mock_settings)
        agent._client = AsyncMock()
        agent._client.acreate_message.return_value = mock_response

        for event, score in high_priority[:1]:
            result = await agent.process(
                ScoutInput(event=event, relevant_entities=["贵州茅台", "600519"])
            )

            assert len(result.facts) == 2
            assert result.facts[0].subject == "贵州茅台"
            assert result.facts[0].predicate == "营收同比"

            # Step 5: Store extracted facts
            async for session in db.get_session():
                fact_repo = ExtractedFactRepository(session)
                for fact in result.facts:
                    await fact_repo.add(fact)

                # Verify facts are stored
                stored = await fact_repo.list_by_event_id(event.event_id)
                assert len(stored) == 2

    async def test_low_score_skips_extraction(
        self, db, sample_news_df, sample_notice_df, mock_settings
    ) -> None:
        """Events below threshold are not sent to Scout."""
        # Create a low-credibility event
        low_cred_df = sample_news_df.copy()
        low_cred_df["新闻标题"] = ["普通市场消息"]

        with (
            patch(
                "loom.data.ingestion.akshare_collector.ak.stock_news_em",
                return_value=low_cred_df,
            ),
            patch(
                "loom.data.ingestion.akshare_collector.ak.stock_notice_report",
                return_value=sample_notice_df,
            ),
        ):
            collector = AkshareCollector(
                stock_code="600519", source_credibility=0.1
            )
            events = await collector.collect()

        scorer = ImportanceScorer(watchlist=[])
        scores = [(e, scorer.score(e)) for e in events]
        high_priority = [(e, s) for e, s in scores if s >= THRESHOLD_HIGH]

        # With low credibility and no watchlist match, nothing should pass
        assert len(high_priority) == 0

    async def test_database_roundtrip(self, db) -> None:
        """Events and facts survive full database roundtrip."""
        from loom.data.models.raw_event import RawEvent, SourceType

        event = RawEvent(
            source_type=SourceType.NEWS,
            source_credibility=0.8,
            raw_content="Test content with 48% growth",
            raw_title="Test Title",
            metadata={"stock_code": "600519"},
        )

        # Store
        async for session in db.get_session():
            repo = RawEventRepository(session)
            saved = await repo.add(event)

        # Retrieve
        async for session in db.get_session():
            repo = RawEventRepository(session)
            retrieved = await repo.get_by_event_id(saved.event_id)

        assert retrieved is not None
        assert retrieved.raw_content == event.raw_content
        assert retrieved.metadata == {"stock_code": "600519"}
