# ADR-002: Pydantic for All Schemas

## Status

Accepted

## Context

Loom needs to define data models for:
- Configuration settings
- API request/response payloads
- Agent input/output structures
- Database models (future)

Options considered:
1. Dataclasses + manual validation
2. Pydantic v2
3. TypedDict + custom validation

## Decision

Use **Pydantic v2** for all data schemas across the system.

## Consequences

### Positive
- Built-in validation with clear error messages
- JSON Schema generation for API documentation
- Seamless integration with `pydantic-settings` for configuration
- Type safety — IDE support and static analysis
- Serialization/deserialization in one place
- Wide ecosystem support (FastAPI, etc.)

### Negative
- Slightly heavier than raw dataclasses
- Learning curve for Pydantic-specific patterns

### Neutral
- All models use `BaseModel` from `pydantic`
- Field descriptions are required for documentation
- Settings use `BaseSettings` from `pydantic_settings`
