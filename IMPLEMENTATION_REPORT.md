# AgentFix — Implementation and verification report

**Date:** 22 December 2026  
**Mode:** mock by default; no paid external model calls or remote GitHub writes.  
**Delivery:** runnable portfolio repository, not production-certified deployment.

## Implemented and verified

- Python 3.12.16 local runtime; reproducible uv lock generated and full optional dependencies installed.
- Three synthetic reference agents with explicit rules and deterministic fixture-backed lookup tools.
- 180 generated cases (18 domain families, eight failure categories, 60 optimization / 60 development / 60 heldout; 20 per agent per split). Dataset manifest validated.
- Typed traces, idempotency, deterministic assertion evaluation, controlled reruns, failure evidence, prompt candidate generation, development selection and independent heldout comparison.
- Native and actual LangGraph stage execution. All three LangGraph demo experiments accepted the predefined improved mock prompt on heldout validation. Rejected, cancelled, manual-review and invalid-prompt checks tested.
- FastAPI API tested through in-process TestClient, including auth, trace execution, detection, background job, idempotency, report and rejection of mock PR writes.
- SQLite persistence and Alembic upgrade to revision 0001 verified.
- Real DeepEval Faithfulness metric invoked using a schema-aware fake judge (no external request); OpenAI-compatible HTTP tool-call flow tested with httpx MockTransport.
- GitHub branch, prompt file update, evidence commit and draft PR contract tested via MockTransport; actual locally generated patches passed git apply --check.
- Browser dashboard HTML served via API; Streamlit inspector source and installed dependency supplied. Visual rendering in a live browser not verified.
- Docker Compose and both CI definitions parsed as valid YAML; no Docker execution.
- Actual mock benchmark and actual demo evidence are included in benchmarks/results/.

## Test and verification results

| Check | Result |
|---|---|
| uv sync --extra full --extra dev | Passed; lockfile created |
| pytest -q --cov=agentfix | 23 passed, 2 skipped; 86% total application coverage (659 of 765 statements) |
| Ruff check | Passed |
| mypy agentfix/config.py agentfix/schemas.py --follow-imports=skip | Passed; limited to config and typed schema modules |
| Dataset validation | Passed, 180 cases |
| SQLite Alembic upgrade / current | Passed; revision 0001 (head) |
| Native reference demo | Passed, 3 accepted mock experiments |
| Actual LangGraph demo | Passed, 3 accepted mock experiments |
| Mock GitHub and provider HTTP contract tests | Passed |
| DeepEval fake-judge contract test | Passed |
| git apply --check on 3 generated patches | Passed |
| Docker/CI YAML parse | Passed |
| PostgreSQL service attempt | Blocked: pgserver could not create AF_UNIX socket (PermissionError: Operation not permitted) |
| Redis/RQ service test | Skipped; no Redis daemon configured |
| Docker image / Compose launch | Not run: Docker CLI unavailable |
| Real LLM or GitHub writes | Not run: no authorization or credentials |

Test warnings: pytest-asyncio default fixture loop-scope deprecation; no failure. The two skipped tests cover real PostgreSQL and Redis service availability.

## Measured mock benchmark

Each concurrency setting ran 360 executions (180 baseline + 180 candidate), 1,080 total. The candidate is a predefined mock directive set. The local mock has no network or paid tokens, so performance is **not** transferable to a live LLM.

| Concurrency | Executions | Local throughput (cases/s) | Heldout task completion (baseline → candidate) | Heldout regression |
|---:|---:|---:|---:|---:|
| 1 | 360 | 13,865.1 | 50% → 100% | 0% |
| 5 | 360 | 17,596.3 | 50% → 100% | 0% |
| 10 | 360 | 19,396.8 | 50% → 100% | 0% |

The three separately executed LangGraph demo runs each compared 20 heldout cases and measured 50% → 100% mock task completion with zero regression. Raw per-case evaluation evidence, selected patch and run summary for each agent are included under benchmarks/results/demo. Benchmark JSON includes measured p50/p95, counts, setup and manifest hash. Mock token count and cost are null, not invented.

## Decisions and remaining gaps relative to the full master specification

- Compact modular architecture and a JSON/JSONB record envelope replaced the originally proposed 14 normalized tables; SQLAlchemy PostgreSQL and migration paths exist, but real PostgreSQL testing was blocked.
- Native runner and SQLite default allow free local execution. Docker config selects RQ/PostgreSQL/LangGraph. RQ service processing and Docker build remain externally unverified. Cancellation is stage-granular; the native job queue is not durable. Distributed leases, retries and stale-job repair are not fully implemented; live resume intentionally halts for budget reconciliation.
- Synthetic reference agents support lookup tools and information decisions, not real appointments, refunds or banking transactions. Agent registry is fixed, not dynamically editable. VoxEval can send normalized traces using the API; no separate VoxEval integration was tested.
- DeepEval semantic evaluation is integrated and contract-tested with fake responses. Independent human gold-label calibration and real judge agreement are not measured. Real live improvement, repeatability, pricing and latency are unknown.
- Security uses basic redaction, bounded budgets and input validation; no full public API security, comprehensive PII detector or prompt-injection guarantee. Remote GitHub operations are sequential and can require manual partial-failure recovery.
- Prometheus HTTP metrics and persisted run history are present; complete OpenTelemetry export/tracing, distributed monitoring and full audit event tables are not implemented. The dashboard is functional source, not fully browser-render verified. Advanced filtering and separate editable agent management are not complete.
- Type-checking scope is explicitly limited to schemas and config; coverage is overall measured application coverage, not proof all behaviors work. The locked Python dependencies were verified on Python 3.12, not every supported version.

## Running the repository

    uv sync --frozen --extra full --extra dev
    uv run alembic upgrade head
    AGENTFIX_WORKFLOW=langgraph uv run --extra full python scripts/demo.py
    uv run --extra full uvicorn agentfix.main:app --host 127.0.0.1 --port 8000

Open http://localhost:8000. For additional instructions see README.md. Use the mock results only as functional testing evidence; run an explicitly authorized live benchmark before claiming real LLM improvements on a resume.
