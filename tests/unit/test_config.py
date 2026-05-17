"""Tests for loom.config module."""

import pytest
from pydantic import ValidationError

from loom.config import Settings, get_settings


class TestSettings:
    """Tests for the Settings class."""

    def test_settings_loads_with_required_key(self, monkeypatch: pytest.MonkeyPatch) -> None:
        """Settings loads successfully when ANTHROPIC_API_KEY is provided."""
        monkeypatch.setenv("ANTHROPIC_API_KEY", "test-key-123")
        settings = Settings()
        assert settings.anthropic_api_key == "test-key-123"

    def test_settings_defaults(self, monkeypatch: pytest.MonkeyPatch) -> None:
        """Default values are applied for optional fields."""
        monkeypatch.setenv("ANTHROPIC_API_KEY", "test-key")
        monkeypatch.delenv("ANTHROPIC_BASE_URL", raising=False)
        monkeypatch.delenv("CLAUDE_MODEL", raising=False)
        monkeypatch.delenv("CLAUDE_MAX_TOKENS", raising=False)
        monkeypatch.delenv("LOG_LEVEL", raising=False)
        monkeypatch.delenv("DB_PATH", raising=False)
        settings = Settings()
        assert settings.anthropic_base_url == "https://api.anthropic.com"
        assert settings.claude_model == "claude-sonnet-4-20250514"
        assert settings.claude_max_tokens == 4096
        assert settings.log_level == "INFO"
        assert settings.log_file is None
        assert settings.trace_enabled is True
        assert settings.db_path == "data/loom.db"

    def test_settings_missing_api_key_raises(self, monkeypatch: pytest.MonkeyPatch) -> None:
        """ValidationError raised when ANTHROPIC_API_KEY is missing."""
        monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
        with pytest.raises(ValidationError) as exc_info:
            Settings()
        assert "anthropic_api_key" in str(exc_info.value).lower()

    def test_settings_custom_values(self, monkeypatch: pytest.MonkeyPatch) -> None:
        """Custom values override defaults."""
        monkeypatch.setenv("ANTHROPIC_API_KEY", "custom-key")
        monkeypatch.setenv("ANTHROPIC_BASE_URL", "https://custom.api.com")
        monkeypatch.setenv("CLAUDE_MODEL", "claude-opus-4-20250514")
        monkeypatch.setenv("CLAUDE_MAX_TOKENS", "8192")
        monkeypatch.setenv("LOG_LEVEL", "DEBUG")
        monkeypatch.setenv("DB_PATH", "custom/path.db")
        settings = Settings()
        assert settings.anthropic_base_url == "https://custom.api.com"
        assert settings.claude_model == "claude-opus-4-20250514"
        assert settings.claude_max_tokens == 8192
        assert settings.log_level == "DEBUG"
        assert settings.db_path == "custom/path.db"

    def test_settings_case_insensitive(self, monkeypatch: pytest.MonkeyPatch) -> None:
        """Environment variable names are case-insensitive."""
        monkeypatch.setenv("anthropic_api_key", "lowercase-key")
        settings = Settings()
        assert settings.anthropic_api_key == "lowercase-key"


class TestGetSettings:
    """Tests for the get_settings function."""

    def test_returns_settings_instance(self, monkeypatch: pytest.MonkeyPatch) -> None:
        """get_settings returns a Settings instance."""
        monkeypatch.setenv("ANTHROPIC_API_KEY", "test-key")
        settings = get_settings()
        assert isinstance(settings, Settings)
