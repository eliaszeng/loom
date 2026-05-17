"""Global test fixtures and configuration for Loom tests."""

import os
from pathlib import Path

import pytest

from loom.config import Settings
from loom.log import set_trace_id, setup_logger


def pytest_configure(config: pytest.Config) -> None:
    """Load .env.test if it exists and configure test environment."""
    env_test = Path(__file__).parent.parent / ".env.test"
    if env_test.exists():
        for line in env_test.read_text().splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                key, value = line.split("=", 1)
                os.environ.setdefault(key.strip(), value.strip())


@pytest.fixture(autouse=True)
def _reset_trace_id() -> None:
    """Reset trace_id before each test."""
    set_trace_id("")


@pytest.fixture
def mock_settings(monkeypatch: pytest.MonkeyPatch) -> Settings:
    """Create Settings with test-safe defaults.

    Returns:
        Settings instance with mock API key.
    """
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test-key-for-testing")
    monkeypatch.delenv("ANTHROPIC_BASE_URL", raising=False)
    monkeypatch.delenv("CLAUDE_MODEL", raising=False)
    monkeypatch.delenv("LOG_LEVEL", raising=False)
    monkeypatch.delenv("LOG_FILE", raising=False)
    return Settings()


@pytest.fixture
def test_log_setup() -> None:
    """Configure logger for testing (no file output)."""
    setup_logger(level="DEBUG", trace_enabled=True)
