# AGENTS.md — Ticketing Platform (Python, Inventory service)

## Sources of truth (read before coding; names come from here)
- `docs/architecture/aggregates-and-invariants.md` — aggregates, value objects, invariants
- `docs/architecture/stateDiagram-ticket-category.md` — allowed operations on TicketCategory
- `docs/architecture/context-map.md` — ERP port and ACL mapping table

## Workflow: Plan → Red → Green
1. Plan: say which spec rule the change implements.
2. Red: write the failing test first.
3. Green: smallest code that passes.
4. Verify: `uv run pytest` (all) or `uv run pytest tests/inventory/architecture_tests` (guards only). A task is done only when 0 tests fail.

## Layers (`services/inventory/`)
- `domain` — aggregates, value objects, `DomainException` subclasses. No sqlalchemy/fastapi, no outer layers, **no public setters** (private `_field` + read-only `@property`).
- `application` — CQRS: Commands change state (tracked load + `save`), Queries read untracked and return `*Dto`. Ports live in `application/ports`.
- `infrastructure` — SQLAlchemy mapping, repositories, `acl/`. ACL modules are private (`_name.py`) and never imported by domain/application/presentation.
- `presentation` — FastAPI controller; only calls CQRS handlers.

## Rules
- Foreign `*_DTO` types never leave `infrastructure/acl`; the port returns domain types only.
- Parse numbers/dates explicitly, never with the system locale.
- Architecture tests: `tests/inventory/architecture_tests`. Translator tests: `tests/inventory/acl_tests`.

## Unit testing conventions
- Arrange – Act – Assert; name `test_<method>_<condition>_<expected>`.
- Test real objects; no mocks of the code under test (no tautological tests). Assert the exact exception type and its `code`.
- Every row of the ACL table in `context-map.md` has its own translator test.
