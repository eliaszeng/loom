"""Claude API client with retry, trace_id injection, and structured logging."""

import asyncio
import time
from typing import Any, AsyncIterator, Iterator

import anthropic
from pydantic import BaseModel, Field

from loom.config import Settings
from loom.exceptions import APIAuthError, APIError, APIRateLimitError, APITimeoutError
from loom.log import get_trace_id, logger


class ClaudeResponse(BaseModel):
    """Unified response model for Claude API calls."""

    content: str = Field(description="The text content of the response")
    model: str = Field(description="Model used for the response")
    input_tokens: int = Field(description="Number of input tokens used")
    output_tokens: int = Field(description="Number of output tokens used")
    trace_id: str = Field(description="Trace ID associated with this request")


class ClaudeClient:
    """Claude API client with retry, trace injection, and logging.

    Wraps the anthropic SDK to provide:
    - Automatic trace_id injection into request metadata
    - Exponential backoff retry (max 3 attempts)
    - Request/response logging
    - Sync and async support
    - Streaming and non-streaming modes
    """

    def __init__(self, settings: Settings) -> None:
        """Initialize the Claude client.

        Args:
            settings: Application settings containing API configuration.
        """
        self._settings = settings
        self._sync_client = anthropic.Anthropic(
            api_key=settings.anthropic_api_key,
            base_url=settings.anthropic_base_url,
        )
        self._async_client = anthropic.AsyncAnthropic(
            api_key=settings.anthropic_api_key,
            base_url=settings.anthropic_base_url,
        )

    def _build_metadata(self) -> dict[str, str]:
        """Build request metadata with trace_id.

        Returns:
            Metadata dict with trace_id.
        """
        return {"trace_id": get_trace_id()}

    def _handle_api_error(self, error: Exception, attempt: int) -> None:
        """Log and translate API errors.

        Args:
            error: The original exception.
            attempt: Current attempt number.

        Raises:
            APIRateLimitError: For rate limit errors.
            APIAuthError: For authentication errors.
            APITimeoutError: For timeout errors.
            APIError: For other API errors.
        """
        trace_id = get_trace_id()
        if isinstance(error, anthropic.RateLimitError):
            logger.warning(
                "Rate limit hit (attempt {attempt}) | trace_id={trace_id}",
                attempt=attempt,
                trace_id=trace_id,
            )
            raise APIRateLimitError(str(error)) from error
        elif isinstance(error, anthropic.AuthenticationError):
            logger.error(
                "Authentication failed | trace_id={trace_id}",
                trace_id=trace_id,
            )
            raise APIAuthError(str(error)) from error
        elif isinstance(error, anthropic.APITimeoutError):
            logger.warning(
                "API timeout (attempt {attempt}) | trace_id={trace_id}",
                attempt=attempt,
                trace_id=trace_id,
            )
            raise APITimeoutError(str(error)) from error
        else:
            logger.error(
                "API error (attempt {attempt}): {error} | trace_id={trace_id}",
                attempt=attempt,
                error=str(error),
                trace_id=trace_id,
            )
            raise APIError(str(error)) from error

    def create_message(
        self,
        prompt: str,
        system: str = "",
        max_tokens: int | None = None,
        temperature: float = 1.0,
    ) -> ClaudeResponse:
        """Send a synchronous message to Claude.

        Args:
            prompt: The user message content.
            system: Optional system prompt.
            max_tokens: Max tokens for the response (defaults to config).
            temperature: Sampling temperature.

        Returns:
            ClaudeResponse with the model's response.

        Raises:
            APIError: On API communication failure after retries.
        """
        trace_id = get_trace_id()
        max_retries = 3
        last_error: Exception | None = None

        for attempt in range(1, max_retries + 1):
            try:
                logger.info(
                    "Claude request (attempt {attempt}) | model={model} | trace_id={trace_id}",
                    attempt=attempt,
                    model=self._settings.claude_model,
                    trace_id=trace_id,
                )

                messages = [{"role": "user", "content": prompt}]
                kwargs: dict[str, Any] = {
                    "model": self._settings.claude_model,
                    "max_tokens": max_tokens or self._settings.claude_max_tokens,
                    "messages": messages,
                    "temperature": temperature,
                    "metadata": self._build_metadata(),
                }
                if system:
                    kwargs["system"] = system

                response = self._sync_client.messages.create(**kwargs)

                content = response.content[0].text if response.content else ""
                result = ClaudeResponse(
                    content=content,
                    model=response.model,
                    input_tokens=response.usage.input_tokens,
                    output_tokens=response.usage.output_tokens,
                    trace_id=trace_id,
                )

                logger.info(
                    "Claude response | tokens={in_t}/{out_t} | trace_id={trace_id}",
                    in_t=result.input_tokens,
                    out_t=result.output_tokens,
                    trace_id=trace_id,
                )
                return result

            except (APIRateLimitError, APIAuthError, APITimeoutError):
                raise
            except Exception as e:
                last_error = e
                if attempt < max_retries:
                    wait_time = 2 ** (attempt - 1)
                    logger.warning(
                        "Retrying in {wait}s (attempt {attempt}/{max}) | trace_id={trace_id}",
                        wait=wait_time,
                        attempt=attempt,
                        max=max_retries,
                        trace_id=trace_id,
                    )
                    time.sleep(wait_time)

        self._handle_api_error(last_error, max_retries)
        raise APIError("Unreachable")  # pragma: no cover

    async def acreate_message(
        self,
        prompt: str,
        system: str = "",
        max_tokens: int | None = None,
        temperature: float = 1.0,
    ) -> ClaudeResponse:
        """Send an asynchronous message to Claude.

        Args:
            prompt: The user message content.
            system: Optional system prompt.
            max_tokens: Max tokens for the response (defaults to config).
            temperature: Sampling temperature.

        Returns:
            ClaudeResponse with the model's response.

        Raises:
            APIError: On API communication failure after retries.
        """
        trace_id = get_trace_id()
        max_retries = 3
        last_error: Exception | None = None

        for attempt in range(1, max_retries + 1):
            try:
                logger.info(
                    "Claude async request (attempt {attempt}) | model={model} | trace_id={trace_id}",
                    attempt=attempt,
                    model=self._settings.claude_model,
                    trace_id=trace_id,
                )

                messages = [{"role": "user", "content": prompt}]
                kwargs: dict[str, Any] = {
                    "model": self._settings.claude_model,
                    "max_tokens": max_tokens or self._settings.claude_max_tokens,
                    "messages": messages,
                    "temperature": temperature,
                    "metadata": self._build_metadata(),
                }
                if system:
                    kwargs["system"] = system

                response = await self._async_client.messages.create(**kwargs)

                content = response.content[0].text if response.content else ""
                result = ClaudeResponse(
                    content=content,
                    model=response.model,
                    input_tokens=response.usage.input_tokens,
                    output_tokens=response.usage.output_tokens,
                    trace_id=trace_id,
                )

                logger.info(
                    "Claude async response | tokens={in_t}/{out_t} | trace_id={trace_id}",
                    in_t=result.input_tokens,
                    out_t=result.output_tokens,
                    trace_id=trace_id,
                )
                return result

            except (APIRateLimitError, APIAuthError, APITimeoutError):
                raise
            except Exception as e:
                last_error = e
                if attempt < max_retries:
                    wait_time = 2 ** (attempt - 1)
                    logger.warning(
                        "Retrying in {wait}s (attempt {attempt}/{max}) | trace_id={trace_id}",
                        wait=wait_time,
                        attempt=attempt,
                        max=max_retries,
                        trace_id=trace_id,
                    )
                    await asyncio.sleep(wait_time)

        self._handle_api_error(last_error, max_retries)
        raise APIError("Unreachable")  # pragma: no cover

    def create_message_stream(
        self,
        prompt: str,
        system: str = "",
        max_tokens: int | None = None,
        temperature: float = 1.0,
    ) -> Iterator[str]:
        """Send a streaming synchronous message to Claude.

        Args:
            prompt: The user message content.
            system: Optional system prompt.
            max_tokens: Max tokens for the response (defaults to config).
            temperature: Sampling temperature.

        Yields:
            Text chunks as they arrive.

        Raises:
            APIError: On API communication failure.
        """
        trace_id = get_trace_id()
        logger.info(
            "Claude stream request | model={model} | trace_id={trace_id}",
            model=self._settings.claude_model,
            trace_id=trace_id,
        )

        try:
            messages = [{"role": "user", "content": prompt}]
            kwargs: dict[str, Any] = {
                "model": self._settings.claude_model,
                "max_tokens": max_tokens or self._settings.claude_max_tokens,
                "messages": messages,
                "temperature": temperature,
                "metadata": self._build_metadata(),
            }
            if system:
                kwargs["system"] = system

            with self._sync_client.messages.stream(**kwargs) as stream:
                for text in stream.text_stream:
                    yield text

            logger.info("Claude stream completed | trace_id={trace_id}", trace_id=trace_id)

        except Exception as e:
            logger.error(
                "Claude stream error: {error} | trace_id={trace_id}",
                error=str(e),
                trace_id=trace_id,
            )
            self._handle_api_error(e, 1)

    async def acreate_message_stream(
        self,
        prompt: str,
        system: str = "",
        max_tokens: int | None = None,
        temperature: float = 1.0,
    ) -> AsyncIterator[str]:
        """Send a streaming asynchronous message to Claude.

        Args:
            prompt: The user message content.
            system: Optional system prompt.
            max_tokens: Max tokens for the response (defaults to config).
            temperature: Sampling temperature.

        Yields:
            Text chunks as they arrive.

        Raises:
            APIError: On API communication failure.
        """
        trace_id = get_trace_id()
        logger.info(
            "Claude async stream request | model={model} | trace_id={trace_id}",
            model=self._settings.claude_model,
            trace_id=trace_id,
        )

        try:
            messages = [{"role": "user", "content": prompt}]
            kwargs: dict[str, Any] = {
                "model": self._settings.claude_model,
                "max_tokens": max_tokens or self._settings.claude_max_tokens,
                "messages": messages,
                "temperature": temperature,
                "metadata": self._build_metadata(),
            }
            if system:
                kwargs["system"] = system

            async with self._async_client.messages.stream(**kwargs) as stream:
                async for text in stream.text_stream:
                    yield text

            logger.info(
                "Claude async stream completed | trace_id={trace_id}",
                trace_id=trace_id,
            )

        except Exception as e:
            logger.error(
                "Claude async stream error: {error} | trace_id={trace_id}",
                error=str(e),
                trace_id=trace_id,
            )
            self._handle_api_error(e, 1)
