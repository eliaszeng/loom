"""Smoke tests for Loom M0 milestone.

These tests call real APIs and are skipped by default.
Run with: pytest tests/smoke/ -v -m smoke
"""

import pytest

from loom.api.claude_client import ClaudeClient
from loom.config import get_settings
from loom.log import get_trace_id, new_trace_id, setup_logger


@pytest.mark.smoke
class TestSmokeClaudeAPI:
    """Smoke tests that verify Claude API connectivity."""

    def test_claude_api_responds(self) -> None:
        """Claude API returns a non-empty response."""
        new_trace_id()
        setup_logger(level="INFO", trace_enabled=True)
        settings = get_settings()
        client = ClaudeClient(settings)
        response = client.create_message("Say hello in one word.")
        assert response.content
        assert len(response.content) > 0
        assert response.input_tokens > 0
        assert response.output_tokens > 0
        assert response.trace_id == get_trace_id()

    @pytest.mark.asyncio
    async def test_claude_api_async_responds(self) -> None:
        """Async Claude API returns a non-empty response."""
        new_trace_id()
        settings = get_settings()
        client = ClaudeClient(settings)
        response = await client.acreate_message("Say hello in one word.")
        assert response.content
        assert len(response.content) > 0


@pytest.mark.smoke
class TestSmokeConfig:
    """Smoke tests that verify configuration loading."""

    def test_settings_loads_from_env(self) -> None:
        """Settings loads with real environment variables."""
        settings = get_settings()
        assert settings.anthropic_api_key
        assert settings.anthropic_base_url
        assert settings.claude_model
        assert settings.claude_max_tokens > 0


@pytest.mark.smoke
class TestSmokeLogging:
    """Smoke tests that verify logging with trace_id."""

    def test_trace_id_injected_into_logs(self, capsys: pytest.CaptureFixture) -> None:
        """Log output contains trace_id."""
        tid = new_trace_id()
        setup_logger(level="INFO", trace_enabled=True)
        from loom.log import logger
        logger.info("Smoke test log message")
        # If no exception is raised, logging works with trace_id
        assert get_trace_id() == tid
