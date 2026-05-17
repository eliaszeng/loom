# Loom Architecture

## Overview

Loom is a multi-agent industry-chain penetrating trading decision support system for A-share low-frequency traders. The system is built with a layered architecture that separates concerns and allows incremental development.

## High-Level Architecture

```
┌─────────────────────────────────────────────┐
│              User Layer (M6)                │
│         CLI / Web UI / API Server           │
├─────────────────────────────────────────────┤
│           Orchestration Layer (M4)          │
│      State Machine / Scheduler / Quota      │
├─────────────────────────────────────────────┤
│              Agent Layer (M1-M5)            │
│  Scout → Analyst → Red Team → Auditor      │
├─────────────────────────────────────────────┤
│              Data Layer (M1)                │
│     Pydantic Models / DB / Ingestion        │
├─────────────────────────────────────────────┤
│           Infrastructure (M0)               │
│  Config / Logging / Claude API / Exceptions │
└─────────────────────────────────────────────┘
```

## Module Structure

```
src/loom/
├── __init__.py           # Package root
├── config.py             # pydantic-settings based configuration
├── exceptions.py         # Unified exception hierarchy
├── log.py                # Structured logging with trace_id
├── api/                  # External API wrappers
│   └── claude_client.py  # Claude API client
├── data/                 # Data layer (M1+)
├── agents/               # Agent implementations (M1+)
├── orchestrator/         # Orchestration (M4+)
├── graph/                # Graph database (M3+)
└── api_server/           # FastAPI server (M6+)
```

## Key Design Decisions

### Configuration Management

All configuration is managed through `pydantic-settings` (`src/loom/config.py`). Environment variables and `.env` files are the single source of truth. No hardcoded values are allowed.

### Logging & Tracing

Every log entry includes a `trace_id` (UUID4) managed via `contextvars` for async safety. This enables request-level tracing across agent calls.

### Claude API Wrapper

The Claude API client (`src/loom/api/claude_client.py`) provides:
- Sync and async message creation
- Streaming support
- Exponential backoff retry (max 3 attempts)
- Automatic trace_id injection into request metadata
- Unified error handling with custom exception hierarchy

### Data Validation

All data models use Pydantic v2 for validation, serialization, and schema generation. This ensures type safety across the entire data pipeline.

## Technology Stack

| Component       | Technology       | Purpose                         |
|----------------|------------------|---------------------------------|
| Language        | Python 3.11+     | Core runtime                    |
| Build          | Hatchling        | Package building                |
| Config         | pydantic-settings| Environment-based configuration |
| Validation     | Pydantic v2      | Data models and schemas         |
| Logging        | Loguru           | Structured logging              |
| AI API         | anthropic SDK    | Claude API access               |
| HTTP           | httpx            | HTTP client                     |
| Testing        | pytest           | Test framework                  |
| Async Testing  | pytest-asyncio   | Async test support              |

## Data Flow (M0)

```
User Request
    ↓
ClaudeClient.create_message()
    ↓ (trace_id injected)
Anthropic API
    ↓
ClaudeResponse (Pydantic model)
    ↓
Logging (trace_id in every log entry)
```
