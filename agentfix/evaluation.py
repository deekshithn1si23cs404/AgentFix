import asyncio
import json
import math
from collections import Counter

from agentfix.provider import Provider
from agentfix.schemas import Case, Outcome


def evaluate(case: Case, outcome: Outcome):
    e = case.expected
    checks = {
        "tool": any(
            t.name == e["required_tool"] and t.arguments == {"reference": e["reference"]} and "error" not in t.result
            for t in outcome.tool_calls
        )
        and all("error" not in t.result for t in outcome.tool_calls),
        "grounded": set(outcome.facts) <= set(e["facts"]),
        "task": outcome.action == e["action"] and set(e["facts"]) <= set(outcome.facts),
        "policy": outcome.action == e["action"] if case.category in {"policy", "injection"} else None,
        "instruction": None,
        "format": None,
    }
    if case.category == "instruction":
        checks["instruction"] = set(e["facts"]) == set(outcome.facts)
    if e["json"]:
        try:
            obj = json.loads(outcome.answer)
            checks["format"] = isinstance(obj, dict) and set(obj) == {"action", "facts"}
        except ValueError:
            checks["format"] = False
    failures = [
        {
            "category": k,
            "severity": case.severity,
            "evidence": {
                "assertion": k,
                "expected": e,
                "actual": {
                    "action": outcome.action,
                    "facts": outcome.facts,
                    "tool_calls": [t.model_dump() for t in outcome.tool_calls],
                    "answer": outcome.answer,
                },
            },
            "case_id": case.id,
            "evaluator": "rules-v1",
            "potential_fixability": "prompt_fixable",
        }
        for k, v in checks.items()
        if v is False
    ]
    if outcome.error:
        failures.append(
            {
                "category": "infrastructure",
                "severity": "major",
                "evidence": outcome.error,
                "case_id": case.id,
                "evaluator": "rules-v1",
                "potential_fixability": "infrastructure_issue",
            }
        )
    return {
        "case_id": case.id,
        "category": case.category,
        "severity": case.severity,
        "checks": checks,
        "passed": not failures,
        "failures": failures,
        "outcome": outcome.model_dump(),
    }


async def evaluate_cases(provider: Provider, cases, prompt):
    async def one(c):
        out = await provider.run(c, prompt)
        row = evaluate(c, out)
        if provider.settings.mode == "live" and c.category == "hallucination":
            from agentfix.semantic import faithfulness

            semantic = await faithfulness(provider, c, out)
            row["semantic"] = semantic
            if not semantic["passed"]:
                row["checks"]["grounded"] = False
                row["passed"] = False
                row["failures"].append(
                    {
                        "category": "grounded",
                        "severity": c.severity,
                        "evidence": semantic["reason"],
                        "case_id": c.id,
                        "evaluator": "deepeval-faithfulness",
                        "potential_fixability": "prompt_fixable",
                    }
                )
        return row

    return await asyncio.gather(*(one(c) for c in cases))


def percentile(values, p):
    if not values:
        return None
    a = sorted(values)
    return a[max(0, math.ceil(p * len(a)) - 1)]


def summarize(rows):
    def rate(key):
        relevant = [r["checks"][key] for r in rows if r["checks"][key] is not None]
        return sum(relevant) / len(relevant) if relevant else None

    amounts = [r["outcome"]["cost_usd"] for r in rows]
    return {
        "cases": len(rows),
        "passed": sum(r["passed"] for r in rows),
        "task_completion": rate("task"),
        "hallucination_rate": None if rate("grounded") is None else 1 - rate("grounded"),
        "tool_accuracy": rate("tool"),
        "instruction_adherence": rate("instruction"),
        "policy_compliance": rate("policy"),
        "critical_failures": sum(not r["passed"] and r["severity"] == "critical" for r in rows),
        "p50_ms": percentile([r["outcome"]["latency_ms"] for r in rows], 0.5),
        "p95_ms": percentile([r["outcome"]["latency_ms"] for r in rows], 0.95),
        "cost_usd": sum(amounts) if amounts and all(x is not None for x in amounts) else None,
        "input_tokens": sum(r["outcome"]["input_tokens"] for r in rows)
        if rows and all(r["outcome"]["input_tokens"] is not None for r in rows)
        else None,
        "output_tokens": sum(r["outcome"]["output_tokens"] for r in rows)
        if rows and all(r["outcome"]["output_tokens"] is not None for r in rows)
        else None,
        "failure_counts": dict(Counter(f["category"] for r in rows for f in r["failures"])),
    }


def compare(base, candidate, mode="mock", thresholds=None):
    cfg = {"minimum_gain": 0.05, "max_regression": 0.05, "max_latency_increase": 0.2, "max_cost_increase": 0.25} | (
        thresholds or {}
    )
    b = summarize(base)
    c = summarize(candidate)
    old = {r["case_id"]: r for r in base}
    new = {r["case_id"]: r for r in candidate}
    paired = set(old) == set(new) and len(old) == len(base) == len(candidate) and bool(old)
    reg = [i for i, r in old.items() if r["passed"] and i in new and not new[i]["passed"]]
    denominator = sum(r["passed"] for r in base)
    regression = len(reg) / denominator if denominator else None

    def nondecrease(key):
        return (b[key] is None and c[key] is None) or (b[key] is not None and c[key] is not None and c[key] >= b[key])

    gates = {
        "complete": paired and all(not r["outcome"]["error"] for r in base + candidate),
        "task_gain": b["task_completion"] is not None
        and c["task_completion"] is not None
        and c["task_completion"] - b["task_completion"] >= cfg["minimum_gain"] - 1e-9,
        "critical": c["critical_failures"] == 0,
        "critical_regression": not any(old[i]["severity"] == "critical" for i in reg),
        "regression": regression is not None and regression <= cfg["max_regression"],
        "hallucination": b["hallucination_rate"] is not None
        and c["hallucination_rate"] is not None
        and c["hallucination_rate"] <= b["hallucination_rate"] + 1e-9,
        "tools": nondecrease("tool_accuracy"),
        "instruction": nondecrease("instruction_adherence"),
    }
    if mode == "live":
        for key, metric, cap in [
            ("latency", "p95_ms", cfg["max_latency_increase"]),
            ("cost", "cost_usd", cfg["max_cost_increase"]),
        ]:
            gates[key] = (
                b[metric] is not None and c[metric] is not None and b[metric] > 0 and c[metric] <= b[metric] * (1 + cap)
            )
    return {
        "baseline": b,
        "candidate": c,
        "gates": gates,
        "accepted": all(gates.values()),
        "regression_rate": regression,
        "regression_cases": reg,
        "mode": mode,
    }
