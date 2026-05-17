"""Unified exception hierarchy for Loom."""


class LoomError(Exception):
    """Base exception for all Loom errors."""


class ConfigError(LoomError):
    """Configuration-related errors."""


class APIError(LoomError):
    """Claude API communication errors."""


class APIRateLimitError(APIError):
    """Rate limit exceeded."""


class APITimeoutError(APIError):
    """API request timed out."""


class APIAuthError(APIError):
    """Authentication failed with the API."""
