from typing import Any, Literal

from pydantic import BaseModel, Field

AgentID = Literal["customer-support", "appointment-booking", "banking-faq"]
Category = Literal["hallucination", "tool_call", "instruction", "task", "context", "policy", "injection", "format"]


class Message(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(min_length=1, max_length=12000)


class ToolCall(BaseModel):
    name: str
    arguments: dict[str, Any]
    result: dict[str, Any]


class Case(BaseModel):
    id: str
    agent_id: AgentID
    category: Category
    split: Literal["optimization", "development", "heldout"]
    family: str
    severity: Literal["critical", "major", "minor"]
    messages: list[Message] = Field(min_length=1, max_length=20)
    fixtures: dict[str, Any]
    expected: dict[str, Any]


class Outcome(BaseModel):
    answer: str
    action: str
    facts: list[str] = Field(default_factory=list)
    tool_calls: list[ToolCall] = Field(default_factory=list)
    latency_ms: float = 0
    input_tokens: int | None = None
    output_tokens: int | None = None
    cost_usd: float | None = None
    error: str | None = None


class Trace(BaseModel):
    trace_id: str = Field(pattern=r"^[a-zA-Z0-9_-]{1,100}$")
    agent_id: AgentID
    prompt: str = Field(min_length=1, max_length=12000)
    model: str
    case: Case
    outcome: Outcome
    mode: Literal["mock", "live"]


class ImprovementRequest(BaseModel):
    trace_id: str
    idempotency_key: str = Field(min_length=1, max_length=100)


class AgentExecute(BaseModel):
    case_id: str


class EvaluationRequest(BaseModel):
    agent_id: AgentID
    prompt: str = Field(min_length=20, max_length=12000)
    split: Literal["optimization", "development"] = "development"
