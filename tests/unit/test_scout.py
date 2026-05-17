"""Tests for Scout Agent (mocked Claude API)."""

import json
from unittest.mock import AsyncMock

from loom.api.claude_client import ClaudeResponse
from loom.agents.scout import (
    ScoutAgent,
    ScoutInput,
    ScoutOutput,
    _build_user_prompt,
    _parse_facts_from_response,
)
from loom.data.models.raw_event import RawEvent, SourceType


def _sample_event() -> RawEvent:
    """Create a sample raw event for testing."""
    return RawEvent(
        event_id="test-event-001",
        source_type=SourceType.NEWS,
        source_url="http://example.com/news",
        source_credibility=0.8,
        raw_content="贵州茅台一季度营收同比增长48%，净利润达到200亿元。公司宣布未来三年产能扩张计划。",
        raw_title="茅台Q1业绩超预期",
        metadata={"stock_code": "600519"},
    )


SAMPLE_FACTS_RESPONSE = json.dumps(
    [
        {
            "subject": "贵州茅台",
            "predicate": "营收同比",
            "object": "增长48%",
            "raw_quote": "贵州茅台一季度营收同比增长48%",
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
        {
            "subject": "贵州茅台",
            "predicate": "宣布",
            "object": "产能扩张计划",
            "raw_quote": "公司宣布未来三年产能扩张计划",
            "confidence": 0.85,
            "fact_time": "2026-05-10T00:00:00",
            "matched_graph_nodes": ["贵州茅台"],
        },
    ]
)


class TestBuildUserPrompt:
    """Tests for _build_user_prompt helper."""

    def test_includes_event_content(self) -> None:
        """Prompt includes the event's raw content and title."""
        event = _sample_event()
        prompt = _build_user_prompt(event, ["贵州茅台"])
        assert "茅台Q1业绩超预期" in prompt
        assert "营收同比增长48%" in prompt

    def test_includes_entities(self) -> None:
        """Prompt includes relevant entities."""
        event = _sample_event()
        prompt = _build_user_prompt(event, ["贵州茅台", "600519"])
        assert "贵州茅台" in prompt
        assert "600519" in prompt

    def test_empty_entities(self) -> None:
        """Prompt handles empty entity list."""
        event = _sample_event()
        prompt = _build_user_prompt(event, [])
        assert "无" in prompt


class TestParseFactsFromResponse:
    """Tests for _parse_facts_from_response helper."""

    def test_parse_valid_json(self) -> None:
        """Parses a valid JSON array of facts."""
        facts = _parse_facts_from_response(SAMPLE_FACTS_RESPONSE, "evt-1")
        assert len(facts) == 3
        assert facts[0].subject == "贵州茅台"
        assert facts[0].predicate == "营收同比"
        assert facts[0].event_id == "evt-1"

    def test_parse_json_with_code_block(self) -> None:
        """Parses JSON wrapped in markdown code blocks."""
        wrapped = f"```json\n{SAMPLE_FACTS_RESPONSE}\n```"
        facts = _parse_facts_from_response(wrapped, "evt-1")
        assert len(facts) == 3

    def test_parse_single_object(self) -> None:
        """Parses a single JSON object (not in array)."""
        single = json.dumps(
            {
                "subject": "A",
                "predicate": "B",
                "object": "C",
                "raw_quote": "q",
                "confidence": 0.8,
            }
        )
        facts = _parse_facts_from_response(single, "evt-1")
        assert len(facts) == 1

    def test_parse_invalid_json(self) -> None:
        """Returns empty list for invalid JSON."""
        facts = _parse_facts_from_response("not json at all", "evt-1")
        assert facts == []

    def test_parse_empty_list(self) -> None:
        """Returns empty list for empty JSON array."""
        facts = _parse_facts_from_response("[]", "evt-1")
        assert facts == []

    def test_parse_with_fact_time(self) -> None:
        """Parses fact_time when present."""
        facts = _parse_facts_from_response(SAMPLE_FACTS_RESPONSE, "evt-1")
        assert facts[2].fact_time is not None

    def test_parse_missing_fields_use_defaults(self) -> None:
        """Missing optional fields get default values."""
        minimal = json.dumps([{"subject": "X"}])
        facts = _parse_facts_from_response(minimal, "evt-1")
        assert len(facts) == 1
        assert facts[0].predicate == ""
        assert facts[0].confidence == 0.5

    def test_skips_non_dict_items(self) -> None:
        """Non-dict items in array are skipped."""
        data = json.dumps(["not a dict", {"subject": "X", "predicate": "Y", "object": "Z", "raw_quote": "q", "confidence": 0.5}])
        facts = _parse_facts_from_response(data, "evt-1")
        assert len(facts) == 1


class TestScoutAgent:
    """Tests for ScoutAgent with mocked Claude API."""

    async def test_process_extracts_facts(self, mock_settings) -> None:
        """ScoutAgent extracts facts from a raw event."""
        mock_response = ClaudeResponse(
            content=SAMPLE_FACTS_RESPONSE,
            model="test-model",
            input_tokens=100,
            output_tokens=200,
            trace_id="test-trace",
        )

        agent = ScoutAgent(mock_settings)
        agent._client = AsyncMock()
        agent._client.acreate_message.return_value = mock_response

        result = await agent.process(
            ScoutInput(event=_sample_event(), relevant_entities=["贵州茅台"])
        )

        assert isinstance(result, ScoutOutput)
        assert len(result.facts) == 3
        assert result.raw_response == SAMPLE_FACTS_RESPONSE

    async def test_process_empty_response(self, mock_settings) -> None:
        """ScoutAgent handles empty Claude response gracefully."""
        mock_response = ClaudeResponse(
            content="[]",
            model="test-model",
            input_tokens=50,
            output_tokens=10,
            trace_id="test-trace",
        )

        agent = ScoutAgent(mock_settings)
        agent._client = AsyncMock()
        agent._client.acreate_message.return_value = mock_response

        result = await agent.process(ScoutInput(event=_sample_event()))
        assert isinstance(result, ScoutOutput)
        assert result.facts == []

    async def test_process_malformed_response(self, mock_settings) -> None:
        """ScoutAgent handles malformed JSON response gracefully."""
        mock_response = ClaudeResponse(
            content="I cannot extract facts from this.",
            model="test-model",
            input_tokens=50,
            output_tokens=20,
            trace_id="test-trace",
        )

        agent = ScoutAgent(mock_settings)
        agent._client = AsyncMock()
        agent._client.acreate_message.return_value = mock_response

        result = await agent.process(ScoutInput(event=_sample_event()))
        assert isinstance(result, ScoutOutput)
        assert result.facts == []
        assert result.raw_response == "I cannot extract facts from this."

    async def test_process_passes_entities_to_prompt(self, mock_settings) -> None:
        """ScoutAgent passes relevant entities to the system prompt."""
        mock_response = ClaudeResponse(
            content="[]",
            model="test-model",
            input_tokens=50,
            output_tokens=10,
            trace_id="test-trace",
        )

        agent = ScoutAgent(mock_settings)
        agent._client = AsyncMock()
        agent._client.acreate_message.return_value = mock_response

        await agent.process(
            ScoutInput(
                event=_sample_event(),
                relevant_entities=["贵州茅台", "五粮液"],
            )
        )

        # Verify the system prompt contains the entities
        call_kwargs = agent._client.acreate_message.call_args
        system_prompt = call_kwargs.kwargs.get("system", "")
        assert "贵州茅台" in system_prompt
        assert "五粮液" in system_prompt

    async def test_process_uses_zero_temperature(self, mock_settings) -> None:
        """ScoutAgent uses temperature=0 for deterministic extraction."""
        mock_response = ClaudeResponse(
            content="[]",
            model="test-model",
            input_tokens=50,
            output_tokens=10,
            trace_id="test-trace",
        )

        agent = ScoutAgent(mock_settings)
        agent._client = AsyncMock()
        agent._client.acreate_message.return_value = mock_response

        await agent.process(ScoutInput(event=_sample_event()))

        call_kwargs = agent._client.acreate_message.call_args
        assert call_kwargs.kwargs.get("temperature") == 0.0
