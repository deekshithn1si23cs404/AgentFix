import os
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


@dataclass
class Settings:
    mode: str = field(default_factory=lambda: os.getenv("AGENTFIX_MODE", "mock"))
    database: str = field(default_factory=lambda: os.getenv("AGENTFIX_DATABASE", "sqlite:///agentfix.db"))
    api_key: str = field(default_factory=lambda: os.getenv("AGENTFIX_API_KEY", ""))
    queue: str = field(default_factory=lambda: os.getenv("AGENTFIX_QUEUE", "local"))
    workflow: str = field(default_factory=lambda: os.getenv("AGENTFIX_WORKFLOW", "native"))
    redis_url: str = field(default_factory=lambda: os.getenv("AGENTFIX_REDIS_URL", "redis://localhost:6379/0"))
    model: str = field(default_factory=lambda: os.getenv("AGENTFIX_MODEL", ""))
    judge_model: str = field(default_factory=lambda: os.getenv("AGENTFIX_JUDGE_MODEL", ""))
    optimizer_model: str = field(default_factory=lambda: os.getenv("AGENTFIX_OPTIMIZER_MODEL", ""))
    max_requests: int = field(default_factory=lambda: int(os.getenv("AGENTFIX_MAX_REQUESTS", "1000")))
    budget: float = field(default_factory=lambda: float(os.getenv("AGENTFIX_BUDGET_USD", "0")))
    concurrency: int = 5
    deadline_seconds: int = 900
    input_price: float | None = field(
        default_factory=lambda: float(os.environ["AGENTFIX_INPUT_PRICE"]) if os.getenv("AGENTFIX_INPUT_PRICE") else None
    )
    output_price: float | None = field(
        default_factory=lambda: (
            float(os.environ["AGENTFIX_OUTPUT_PRICE"]) if os.getenv("AGENTFIX_OUTPUT_PRICE") else None
        )
    )
