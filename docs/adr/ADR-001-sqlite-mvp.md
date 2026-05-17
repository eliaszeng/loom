# ADR-001: SQLite for MVP

## Status

Accepted

## Context

Loom needs a database to store research data, agent outputs, and analysis results. The system targets A-share low-frequency traders — individual investors who don't need enterprise-grade infrastructure.

Key considerations:
- MVP scope (M0-M1) focuses on getting data ingestion and basic analysis working
- Single-user deployment initially
- Data volume is moderate (thousands of records, not millions)
- Need to minimize operational complexity

## Decision

Use **SQLite** as the database for the MVP phase.

## Consequences

### Positive
- Zero configuration — no database server to install or manage
- Single file storage — easy backups, portable
- Python built-in support via `sqlite3`
- Sufficient performance for single-user, low-frequency trading analysis
- Easy to migrate to PostgreSQL later if needed

### Negative
- Limited concurrent write performance
- No built-in JSON column support (mitigated by Pydantic serialization)
- Migration to PostgreSQL will require schema and query adjustments

### Neutral
- Default path: `data/loom.db` (configurable via `DB_PATH` env var)
- Will be revisited at M3 when graph database is introduced
