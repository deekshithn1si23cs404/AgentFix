# AgentFix — Autonomous AI Agent Improvement Engine

A runnable reference system for detecting conversational AI failures, reproducing them, proposing prompt-only fixes, evaluating paired versions and producing evidence-backed draft pull requests.

**Default is mock mode.** Scripted synthetic behavior demonstrates workflow correctness, not real LLM quality. Three reference agents use synthetic lookup tools, never real transactions. See the implementation report for verified and unverified features.

## Quick start (no Docker or paid API)

Requires Python 3.11+ (verified on 3.12) and uv.

    uv sync --frozen --extra full --extra dev
    uv run alembic upgrade head
    uv run python scripts/demo.py
    uv run uvicorn agentfix.main:app --host 127.0.0.1 --port 8000

Open http://localhost:8000 for the interactive console; http://localhost:8000/docs for Swagger. The demo creates three saved experiments. Inspect evidence, patch, comparisons and gates. Start a new scenario from the console.

To exercise LangGraph locally:

    AGENTFIX_WORKFLOW=langgraph uv run --extra full python scripts/demo.py

Optional Streamlit inspector in another terminal:

    uv run --extra full streamlit run dashboard/Home.py

## Docker / PostgreSQL / Redis

    cp .env.example .env
    docker compose up --build -d
    docker compose exec api python scripts/demo.py

API and browser console on 8000, Streamlit on 8501. Compose configures PostgreSQL, Redis, RQ and LangGraph. Docker builds and real Redis operation were not executable here; see report.

## Architecture

~~~mermaid
flowchart TD
    A[Trace and prompt] --> B[FastAPI]
    B --> C[(SQLAlchemy store)]
    B --> D[Local / RQ workers]
    D --> E[Detect and reproduce]
    E --> F[Generate candidates]
    F --> G[Paired development evaluation]
    G --> H[Freeze winner]
    H --> I[Heldout evaluation]
    I --> J{Quality gates?}
    J -->|Yes| K[Patch and evidence]
    J -->|No| L[Reject / review]
    K --> M[Explicit authorized draft PR]
    C --> N[Dashboard]
~~~

See docs/architecture.md for design tradeoffs.

## Data

180 synthetic cases across 18 domain families, eight categories and three 60-case splits. Each agent has 20 cases per split. Cases are templated variations, not independently human-curated production data. Manifest SHA-256 validates integrity. Run make seed to validate.

## Live provider (explicit opt-in; not externally verified)

Set AGENTFIX_MODE=live, OPENAI_API_KEY, AGENTFIX_MODEL, AGENTFIX_JUDGE_MODEL, AGENTFIX_OPTIMIZER_MODEL, AGENTFIX_INPUT_PRICE and AGENTFIX_OUTPUT_PRICE (USD per million tokens), and AGENTFIX_BUDGET_USD (>0). Set OPENAI_BASE_URL for a compatible endpoint. Native mode requires exported variables or:

    uv run --extra full --env-file .env uvicorn agentfix.main:app

Provider uses OpenAI-compatible HTTP chat completions, a bounded tool loop and JSON output. DeepEval Faithfulness uses the same budget-aware provider for hallucination cases. No silent fallback to mock. Set prices to the highest applicable rates across all models. The spend reservation is an estimate, not an account-wide billing cap; use provider-side limits. Real live tests require your own key and budget; no paid requests were made here.

## GitHub

Dry-run patches and evidence reports are created only for accepted runs. Mock runs cannot write to GitHub. Actual draft PRs require AGENTFIX_GITHUB_WRITE=true, AGENTFIX_GITHUB_REPO=owner/repository, AGENTFIX_GITHUB_TOKEN and AGENTFIX_API_KEY plus explicit POST /api/v1/improvements/{id}/pull-request with X-API-Key. Use a fine-grained token scoped to a sandbox repo. The remote prompt must match the baseline; a dedicated branch receives only the selected prompt and evidence report. Never merges. Remote writes tested through mocked HTTP only.

## Verification

    make lint
    make typecheck
    make test
    make test-integration
    make benchmark

Measured results: benchmarks/results/mock.md and mock.json. The benchmark executes baseline and predefined improved mock directives across 180 cases at each of three concurrency levels. Mock throughput is local Python throughput, not real voice or LLM performance.

## Repository

- agentfix/: application core, provider, evaluator, persistence, API and workflow.
- datasets/: versioned cases and manifest.
- prompts/agents/: reference prompts.
- configs/: quality gates.
- dashboard/: browser and Streamlit interfaces.
- scripts/: data generation and demo.
- benchmarks/: executable benchmark and measured output.
- migrations/: Alembic schema.
- tests/: unit, API, workflow and adapter tests.
- docs/: architecture, methodology, API, interview and security.
- .github/workflows/: CI and mock benchmark.

## Known limitations

Portfolio implementation, not enterprise production software. Native jobs are in-process; cancellation is cooperative at stage boundaries. Persistence uses one SQLAlchemy record envelope instead of individually normalized tables. Automatic live resume, independent judge calibration, distributed retry/recovery, atomic GitHub publishing, comprehensive redaction and multi-tenant auth require further work. See IMPLEMENTATION_REPORT.md.
