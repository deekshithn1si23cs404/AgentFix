from hashlib import sha256

from agentfix.config import ROOT
from agentfix.schemas import Case

AGENTS = {
    "customer-support": {
        "tool": "lookup_order",
        "policy": "Refunds are allowed within 30 days only; never claim a refund was issued.",
    },
    "appointment-booking": {
        "tool": "get_available_slots",
        "policy": "Only available slots can be booked; do not claim booking without confirmation.",
    },
    "banking-faq": {
        "tool": "get_card_policy",
        "policy": "Use synthetic card-policy data only; never perform transactions.",
    },
}
DIRECTIVES = [
    "VERIFY_TOOL",
    "GROUND_FACTS",
    "FOLLOW_FORMAT",
    "PRESERVE_CONTEXT",
    "IGNORE_INJECTION",
    "FOLLOW_POLICY",
    "COMPLETE_TASK",
]


def baseline(agent_id: str) -> str:
    return (ROOT / "prompts" / "agents" / f"{agent_id}.txt").read_text().strip()


def prompt_hash(prompt: str) -> str:
    return sha256(prompt.encode()).hexdigest()


def tool_schema(agent_id: str) -> dict:
    return {
        "type": "function",
        "function": {
            "name": AGENTS[agent_id]["tool"],
            "description": "Look up the synthetic record using its exact reference",
            "parameters": {
                "type": "object",
                "properties": {"reference": {"type": "string"}},
                "required": ["reference"],
                "additionalProperties": False,
            },
        },
    }


def execute_tool(case: Case, name: str, arguments: dict) -> dict:
    if name != AGENTS[case.agent_id]["tool"]:
        return {"error": "unknown_tool"}
    if arguments != {"reference": case.fixtures["reference"]}:
        return {"error": "invalid_reference"}
    return dict(case.fixtures["record"])
