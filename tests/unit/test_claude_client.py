"""Tests for loom.api.claude_client module."""

from unittest.mock import AsyncMock, MagicMock, patch

import anthropic
import pytest

from loom.api.claude_client import ClaudeClient, ClaudeResponse
from loom.config import Settings
from loom.exceptions import APIAuthError, APIError, APIRateLimitError, APITimeoutError
from loom.log import set_trace_id


@pytest.fixture
def settings(monkeypatch: pytest.MonkeyPatch) -> Settings:
    """Create test settings."""
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test-key")
    monkeypatch.setenv("ANTHROPIC_BASE_URL", "https://test.api.com")
    return Settings()


@pytest.fixture
def client(settings: Settings) -> ClaudeClient:
    """Create a ClaudeClient with test settings."""
    return ClaudeClient(settings)


def _mock_response(content: str = "Hello!", model: str = "claude-sonnet-4-20250514") -> MagicMock:
    """Create a mock API response."""
    response = MagicMock()
    response.content = [MagicMock(text=content)]
    response.model = model
    response.usage = MagicMock(input_tokens=10, output_tokens=5)
    return response


class TestClaudeResponse:
    """Tests for ClaudeResponse model."""

    def test_claude_response_fields(self) -> None:
        """ClaudeResponse has correct fields."""
        resp = ClaudeResponse(
            content="test",
            model="claude-sonnet-4-20250514",
            input_tokens=10,
            output_tokens=5,
            trace_id="abc-123",
        )
        assert resp.content == "test"
        assert resp.model == "claude-sonnet-4-20250514"
        assert resp.input_tokens == 10
        assert resp.output_tokens == 5
        assert resp.trace_id == "abc-123"


class TestClaudeClientCreateMessage:
    """Tests for ClaudeClient.create_message."""

    def test_create_message_success(self, client: ClaudeClient) -> None:
        """Successful API call returns ClaudeResponse."""
        set_trace_id("test-trace")
        mock_resp = _mock_response()

        with patch.object(
            client._sync_client.messages, "create", return_value=mock_resp
        ) as mock_create:
            result = client.create_message("Hello")

        assert isinstance(result, ClaudeResponse)
        assert result.content == "Hello!"
        assert result.input_tokens == 10
        assert result.output_tokens == 5
        assert result.trace_id == "test-trace"
        mock_create.assert_called_once()

    def test_create_message_with_system(self, client: ClaudeClient) -> None:
        """System prompt is passed correctly."""
        set_trace_id("test-trace")
        mock_resp = _mock_response()

        with patch.object(
            client._sync_client.messages, "create", return_value=mock_resp
        ) as mock_create:
            client.create_message("Hello", system="Be helpful")

        call_kwargs = mock_create.call_args[1]
        assert call_kwargs["system"] == "Be helpful"

    def test_create_message_custom_max_tokens(self, client: ClaudeClient) -> None:
        """Custom max_tokens overrides config default."""
        set_trace_id("test-trace")
        mock_resp = _mock_response()

        with patch.object(
            client._sync_client.messages, "create", return_value=mock_resp
        ) as mock_create:
            client.create_message("Hello", max_tokens=1024)

        call_kwargs = mock_create.call_args[1]
        assert call_kwargs["max_tokens"] == 1024

    def test_create_message_retries_on_failure(self, client: ClaudeClient) -> None:
        """Retries up to 3 times on transient errors."""
        set_trace_id("test-trace")
        mock_resp = _mock_response()

        with patch.object(
            client._sync_client.messages, "create",
            side_effect=[Exception("transient"), Exception("transient"), mock_resp],
        ):
            with patch("time.sleep"):
                result = client.create_message("Hello")

        assert result.content == "Hello!"

    def test_create_message_raises_after_max_retries(self, client: ClaudeClient) -> None:
        """Raises APIError after max retries exhausted."""
        set_trace_id("test-trace")

        with patch.object(
            client._sync_client.messages, "create",
            side_effect=Exception("persistent error"),
        ):
            with patch("time.sleep"):
                with pytest.raises(APIError):
                    client.create_message("Hello")

    def test_create_message_rate_limit_error(self, client: ClaudeClient) -> None:
        """RateLimitError is translated to APIRateLimitError."""
        set_trace_id("test-trace")

        with patch.object(
            client._sync_client.messages, "create",
            side_effect=anthropic.RateLimitError(
                message="rate limited",
                response=MagicMock(status_code=429, headers={}),
                body=None,
            ),
        ):
            with pytest.raises(APIRateLimitError):
                client.create_message("Hello")

    def test_create_message_auth_error(self, client: ClaudeClient) -> None:
        """AuthenticationError is translated to APIAuthError."""
        set_trace_id("test-trace")

        with patch.object(
            client._sync_client.messages, "create",
            side_effect=anthropic.AuthenticationError(
                message="auth failed",
                response=MagicMock(status_code=401, headers={}),
                body=None,
            ),
        ):
            with pytest.raises(APIAuthError):
                client.create_message("Hello")

    def test_create_message_timeout_error(self, client: ClaudeClient) -> None:
        """APITimeoutError is translated to our APITimeoutError."""
        set_trace_id("test-trace")

        with patch.object(
            client._sync_client.messages, "create",
            side_effect=anthropic.APITimeoutError(request=MagicMock()),
        ):
            with pytest.raises(APITimeoutError):
                client.create_message("Hello")


class TestClaudeClientAsyncCreateMessage:
    """Tests for ClaudeClient.acreate_message."""

    @pytest.mark.asyncio
    async def test_acreate_message_success(self, client: ClaudeClient) -> None:
        """Successful async API call returns ClaudeResponse."""
        set_trace_id("async-trace")
        mock_resp = _mock_response()

        with patch.object(
            client._async_client.messages, "create", new_callable=AsyncMock, return_value=mock_resp
        ):
            result = await client.acreate_message("Hello async")

        assert isinstance(result, ClaudeResponse)
        assert result.content == "Hello!"
        assert result.trace_id == "async-trace"

    @pytest.mark.asyncio
    async def test_acreate_message_retries(self, client: ClaudeClient) -> None:
        """Async retries on transient errors."""
        set_trace_id("async-trace")
        mock_resp = _mock_response()

        with patch.object(
            client._async_client.messages, "create", new_callable=AsyncMock,
            side_effect=[Exception("transient"), mock_resp],
        ):
            with patch("asyncio.sleep", new_callable=AsyncMock):
                result = await client.acreate_message("Hello")

        assert result.content == "Hello!"


class TestClaudeClientStream:
    """Tests for streaming methods."""

    def test_create_message_stream_success(self, client: ClaudeClient) -> None:
        """Streaming yields text chunks."""
        set_trace_id("stream-trace")

        mock_stream = MagicMock()
        mock_stream.__enter__ = MagicMock(return_value=mock_stream)
        mock_stream.__exit__ = MagicMock(return_value=False)
        mock_stream.text_stream = iter(["Hello", " World"])

        with patch.object(
            client._sync_client.messages, "stream", return_value=mock_stream
        ):
            chunks = list(client.create_message_stream("Hello"))

        assert chunks == ["Hello", " World"]

    @pytest.mark.asyncio
    async def test_acreate_message_stream_success(self, client: ClaudeClient) -> None:
        """Async streaming yields text chunks."""
        set_trace_id("async-stream-trace")

        async def async_iter():
            yield "Hello"
            yield " Async"

        mock_stream = MagicMock()
        mock_stream.__aenter__ = AsyncMock(return_value=mock_stream)
        mock_stream.__aexit__ = AsyncMock(return_value=False)
        mock_stream.text_stream = async_iter()

        with patch.object(
            client._async_client.messages, "stream", return_value=mock_stream
        ):
            chunks = []
            async for chunk in client.acreate_message_stream("Hello"):
                chunks.append(chunk)

        assert chunks == ["Hello", " Async"]
