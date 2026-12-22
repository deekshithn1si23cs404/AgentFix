.PHONY: setup up down migrate seed demo test test-integration lint typecheck benchmark verify serve
setup:
	uv sync --frozen --extra full --extra dev
up:
	docker compose up --build -d
down:
	docker compose down
migrate:
	uv run alembic upgrade head
seed:
	uv run python -c 'from agentfix.dataset import validate_dataset; print(validate_dataset())'
demo:
	uv run --extra full python scripts/demo.py
test:
	uv run --extra full --extra dev pytest -q --cov=agentfix
test-integration:
	uv run --extra full --extra dev pytest -q tests/test_api.py tests/test_integrations.py
lint:
	uv run --extra dev ruff check .
typecheck:
	uv run --extra dev mypy agentfix/config.py agentfix/schemas.py --follow-imports=skip
benchmark:
	uv run python benchmarks/run_benchmark.py
serve:
	uv run --extra full uvicorn agentfix.main:app --host 127.0.0.1 --port 8000
verify: lint typecheck test test-integration benchmark
