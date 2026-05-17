"""Application configuration managed via pydantic-settings."""

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables and .env files.

    All configuration is centralized here. No hardcoded values allowed.
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )

    anthropic_api_key: str = Field(
        description="Anthropic API key for Claude access",
    )
    anthropic_base_url: str = Field(
        default="https://api.anthropic.com",
        description="Anthropic API base URL",
    )
    claude_model: str = Field(
        default="claude-sonnet-4-20250514",
        description="Claude model identifier",
    )
    claude_max_tokens: int = Field(
        default=4096,
        description="Maximum tokens for Claude responses",
    )
    log_level: str = Field(
        default="INFO",
        description="Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)",
    )
    log_file: str | None = Field(
        default=None,
        description="Optional log file path for file-based logging",
    )
    trace_enabled: bool = Field(
        default=True,
        description="Whether to enable trace_id injection in logs",
    )
    db_path: str = Field(
        default="data/loom.db",
        description="SQLite database file path",
    )


def get_settings() -> Settings:
    """Create and return a Settings instance.

    Returns:
        Settings: The application settings.
    """
    return Settings()
