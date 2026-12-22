FROM python:3.12-slim
COPY --from=ghcr.io/astral-sh/uv:0.9.26 /uv /uvx /bin/
WORKDIR /app
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --extra full --no-install-project
COPY . .
RUN uv sync --frozen --extra full
ENV PATH="/app/.venv/bin:$PATH" PYTHONUNBUFFERED=1
RUN useradd -m appuser && chown -R appuser:appuser /app
USER appuser
EXPOSE 8000 8501
CMD ["uvicorn","agentfix.main:app","--host","0.0.0.0","--port","8000"]
