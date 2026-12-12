# AGENTS.md — Payments service

- `docs/contracts/openapi-payments.yaml` is the source of truth. Endpoints, DTOs, enums, status codes and `errorCode`s must match it 1:1; change the YAML first.
- Enums serialize as strings; money is a decimal string, never a float.
- `Idempotency-Key` on POST: store the SHA-256 of the request, replay the saved response, `422 idempotency.payload_mismatch` when the body differs.
- Errors are `application/problem+json`. Config comes from environment variables only (`.env.example`).
- Integration tests use real SQL Server and Redis (Testcontainers). **Never** InMemory databases, SQLite or mocked repositories.
