# Loom Coding Conventions

## Python Style

- **Python version**: 3.11+
- **Type annotations**: All public functions must have complete type annotations
- **Docstrings**: Google style, required for all public APIs
- **Line length**: 100 characters max

## Naming Conventions

| Element     | Convention       | Example                |
|-------------|------------------|------------------------|
| Module      | snake_case       | `claude_client.py`     |
| Class       | PascalCase       | `ClaudeClient`         |
| Function    | snake_case       | `create_message()`     |
| Constant    | UPPER_SNAKE_CASE | `MAX_RETRIES`          |
| Private     | _leading_underscore | `_build_metadata()` |

## Logging

- Use `loguru` exclusively — no `print()` statements
- All log entries must include `trace_id`
- Use structured log format: `"{message} | key={value}"`
- Log levels:
  - `DEBUG`: Detailed diagnostic info
  - `INFO`: Normal operations (requests, responses)
  - `WARNING`: Recoverable issues (retries)
  - `ERROR`: Failures requiring attention

## Configuration

- All config through `pydantic-settings` (`src/loom/config.py`)
- No hardcoded values — use `Settings` class
- Environment variables are the source of truth

## Error Handling

- Use the unified exception hierarchy from `src/loom/exceptions.py`
- Never silently swallow exceptions
- Translate third-party exceptions to Loom exceptions
- Log errors before re-raising

## Testing

- Every task must have corresponding tests
- Use `pytest` with `pytest-asyncio` for async tests
- Mock external API calls in unit tests
- Smoke tests use `@pytest.mark.smoke` and call real APIs
- Integration tests use `@pytest.mark.integration`

## Git Conventions

### Commit Messages

Format: `[M0-TXXX] type: description`

Types:
- `feat`: New feature
- `fix`: Bug fix
- `refactor`: Code refactoring
- `test`: Adding/updating tests
- `docs`: Documentation
- `chore`: Build/tooling changes

### Examples

```
[M0-T000] chore: project initialization scaffold
[M0-T001] feat: configuration management with pydantic-settings
[M0-T002] feat: structured logging with trace_id via loguru + contextvars
[M0-T003] feat: Claude API wrapper with retry, trace injection, and logging
```

## Dependencies

- Only add dependencies listed in the current milestone's dependency list
- M0 dependencies: `anthropic`, `pydantic`, `pydantic-settings`, `loguru`, `pytest`, `pytest-asyncio`, `httpx`
- Document any new dependency addition in the milestone progress file

## File Organization

- Business code: `src/loom/`
- Tests: `tests/` (unit, integration, smoke)
- Docs: `docs/` (architecture, conventions, ADRs, milestones)
- Scripts: `scripts/` (operational tooling)
