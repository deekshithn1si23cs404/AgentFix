# API reference

OpenAPI JSON at /openapi.json; interactive Swagger at /docs. Routes below use /api/v1.

- GET /agents and /cases (optimization-only catalog)
- POST /agents/{agent_id}/execute: {"case_id":"case-010"}
- POST /traces: Trace schema (Swagger); POST /traces/import: JSONL
- GET /traces, /traces/{id}; POST /traces/{id}/detect
- GET /failures; POST /failures/{id}/replay (trace ID)
- POST /improvements: {"trace_id":"...","idempotency_key":"unique"} (202)
- GET /improvements, /improvements/{id}; POST /improvements/{id}/cancel
- POST /evaluations: {"agent_id":"customer-support","prompt":"...","split":"development"} (202); GET /evaluations/{id}
- GET /agents/{id}/prompts
- GET /reports/{id}: Markdown
- POST /improvements/{id}/pull-request: explicitly authorized write (accepted live runs only)
- GET /health, /ready, /metrics at root

Include X-API-Key for mutations if configured. Reads are not protected in this local-development build.
