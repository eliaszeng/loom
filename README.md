# Loom

A multi-agent industry-chain penetrating trading decision support system for A-share low-frequency traders.

## Quick Start

```bash
# Install dependencies
uv sync

# Copy environment config
cp .env.example .env
# Edit .env and set ANTHROPIC_API_KEY

# Run tests
uv run pytest tests/ -v

# Run smoke tests (requires valid API key)
uv run pytest tests/smoke/ -v -m smoke
```

## Project Structure

```
src/loom/          — Business code
tests/             — Tests (unit, integration, smoke)
docs/              — Architecture docs, ADRs, milestone progress
scripts/           — Operational scripts
```

## Development

See [docs/CONVENTIONS.md](docs/CONVENTIONS.md) for coding standards and [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for architecture decisions.
