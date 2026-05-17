# ADR-003: Claude API Wrapper

## Status

Accepted

## Context

Loom uses Claude as its primary AI model for research analysis. Multiple agents (Scout, Analyst, Red Team, Auditor) will need to call the Claude API.

Direct use of the `anthropic` SDK in every agent would lead to:
- Duplicated retry logic
- Inconsistent error handling
- No request tracing across agents
- Missing observability (request/response logging)

## Decision

Create a dedicated `ClaudeClient` wrapper (`src/loom/api/claude_client.py`) that all agents use instead of calling the Anthropic SDK directly.

## Consequences

### Positive
- Single place for retry logic (exponential backoff, max 3 attempts)
- Automatic `trace_id` injection for request tracing
- Structured request/response logging via loguru
- Unified error handling with custom exception hierarchy
- Easy to swap models or add middleware
- Testable — mock the client, not the SDK

### Negative
- Additional abstraction layer
- Must be kept in sync with SDK updates

### Neutral
- Supports sync (`create_message`) and async (`acreate_message`)
- Supports streaming (`create_message_stream`, `acreate_message_stream`)
- Model and max_tokens read from `Settings`, not hardcoded
- Business code must never use `anthropic.Anthropic()` directly
