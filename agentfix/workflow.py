import asyncio
import time
import uuid
from hashlib import sha256

import yaml

from agentfix.agents import prompt_hash
from agentfix.config import ROOT, Settings
from agentfix.dataset import load_cases
from agentfix.evaluation import compare, evaluate, evaluate_cases, summarize
from agentfix.github import patch, report_markdown
from agentfix.provider import Provider, ProviderError
from agentfix.schemas import Trace
from agentfix.security import valid_prompt
from agentfix.store import Store

STAGES = ["detect", "reproduce", "optimize", "validate", "report"]


class Workflow:
    def __init__(self, store: Store, settings: Settings):
        self.store = store
        self.settings = settings

    def new(self, trace_id, key):
        rid = str(uuid.uuid5(uuid.NAMESPACE_URL, "agentfix:" + key))
        run = {
            "id": rid,
            "trace_id": trace_id,
            "status": "queued",
            "mode": self.settings.mode,
            "stage": 0,
            "history": [],
        }
        if not self.store.create("run", rid, run):
            existing = self.store.get("run", rid)
            if existing["trace_id"] != trace_id:
                raise ValueError("Idempotency key conflict")
            return existing, False
        return run, True

    def persist(self, r):
        self.store.put("run", r["id"], r)

    async def execute(self, run_id):
        r = self.store.get("run", run_id)
        if r["status"] not in {"queued", "running"}:
            return r
        try:
            provider = Provider(self.settings)
        except (ValueError, RuntimeError, ProviderError) as exc:
            r.update(status="failed", error=str(exc)[:200])
            self.persist(r)
            return r
        if self.settings.mode == "live" and r["stage"] > 0:
            r.update(status="manual_review", error="Live resume requires persisted budget reconciliation")
            self.persist(r)
            return r
        trace = Trace.model_validate(self.store.get("trace", r["trace_id"]))
        r.update(status="running", agent_id=trace.agent_id, baseline_prompt=trace.prompt)
        start = time.perf_counter()
        thresholds = yaml.safe_load((ROOT / "configs" / "quality_gates.yaml").read_text())

        def checkpoint(stage):
            r["stage"] = stage
            r["history"].append({"stage": STAGES[stage - 1], "elapsed_seconds": time.perf_counter() - start})
            self.persist(r)

        async def detect():
            if trace.case.split == "heldout" or trace.case.id in {c.id for c in load_cases("heldout")}:
                r.update(status="manual_review", error="Held-out traces cannot enter optimizer")
                return
            if trace.mode != self.settings.mode or trace.agent_id != trace.case.agent_id:
                r.update(status="manual_review", error="Trace mode or agent mismatch")
                return
            r["failure"] = evaluate(trace.case, trace.outcome)
            if r["failure"]["passed"]:
                r["status"] = "no_failure"
            elif trace.outcome.error:
                r["status"] = "manual_review"

        async def reproduce():
            out = await provider.run(trace.case, trace.prompt)
            replay = evaluate(trace.case, out)
            r["reproduction"] = {
                "recorded_failure": not r["failure"]["passed"],
                "rerun_failed": not replay["passed"],
                "attempts": 1,
                "result": replay,
            }
            if replay["passed"] or out.error:
                r["status"] = "manual_review"
            elif any(t.result.get("error") not in {None, "invalid_reference", "unknown_tool"} for t in out.tool_calls):
                r.update(
                    status="manual_review",
                    hypothesis={"fixability": "tool_implementation_issue", "evidence": replay["failures"]},
                )
            else:
                r["hypothesis"] = {
                    "fixability": "prompt_fixable",
                    "evidence": r["failure"]["failures"],
                    "hypothesis": "Missing or ambiguous behavior guidance; candidate test required.",
                }

        async def optimize():
            cases = load_cases("development", trace.agent_id)
            base = await evaluate_cases(provider, cases, trace.prompt)
            r["development_baseline"] = summarize(base)
            r["development_baseline_rows"] = base
            r["candidates"] = []
            winner = None
            current = trace.prompt
            for iteration in range(2):
                for prompt in await provider.candidates(current, r["failure"]["failures"]):
                    if not valid_prompt(prompt) or prompt == trace.prompt:
                        continue
                    rows = await evaluate_cases(provider, cases, prompt)
                    result = compare(base, rows, self.settings.mode, thresholds)
                    item = {
                        "id": prompt_hash(prompt),
                        "iteration": iteration + 1,
                        "prompt": prompt,
                        "diff": patch(trace.agent_id, trace.prompt, prompt),
                        "comparison": result,
                        "rows": rows,
                        "parent_prompt_hash": prompt_hash(current),
                        "rationale": "Evaluate candidate against development cases; promotion requires all gates.",
                    }
                    r["candidates"].append(item)
                    if result["accepted"] and (
                        winner is None
                        or result["candidate"]["task_completion"] > winner["comparison"]["candidate"]["task_completion"]
                    ):
                        winner = item
                if winner:
                    break
                if r["candidates"]:
                    current = max(r["candidates"], key=lambda a: a["comparison"]["candidate"]["task_completion"])[
                        "prompt"
                    ]
            if not winner:
                r["status"] = "rejected"
            else:
                r.update(selected_prompt=winner["prompt"], selected_hash=winner["id"])

        async def validate():
            # No holdout rows are passed to the optimizer.
            cases = load_cases("heldout", trace.agent_id)
            base = await evaluate_cases(provider, cases, trace.prompt)
            candidate = await evaluate_cases(provider, cases, r["selected_prompt"])
            r["heldout_baseline"] = base
            r["heldout_candidate"] = candidate
            r["comparison"] = compare(base, candidate, self.settings.mode, thresholds)
            r["status"] = "accepted" if r["comparison"]["accepted"] else "rejected"

        async def report():
            r["dataset_hash"] = sha256((ROOT / "datasets" / "cases.json").read_bytes()).hexdigest()
            if r["status"] == "accepted":
                r["patch"] = patch(trace.agent_id, trace.prompt, r["selected_prompt"])
            r["report"] = report_markdown(r)

        funcs = [detect, reproduce, optimize, validate, report]

        async def step(index):
            if self.store.get("cancel", run_id):
                r["status"] = "cancelled"
            if index >= r["stage"] and (r["status"] == "running" or index == 4):
                await funcs[index]()
                checkpoint(index + 1)

        try:
            async with asyncio.timeout(self.settings.deadline_seconds):
                if self.settings.workflow == "langgraph":
                    from typing import TypedDict

                    from langgraph.graph import END, START, StateGraph

                    class GraphState(TypedDict):
                        index: int

                    graph = StateGraph(GraphState)
                    for i, name in enumerate(STAGES):

                        def make_node(index):
                            async def node(state):
                                await step(index)
                                return {"index": index + 1}

                            return node

                        graph.add_node(name, make_node(i))
                        if i == 0:
                            graph.add_edge(START, name)
                    for i, name in enumerate(STAGES[:-1]):

                        def route(state, index=i):
                            return STAGES[index + 1] if r["status"] == "running" else "report"

                        graph.add_conditional_edges(name, route, {STAGES[i + 1]: STAGES[i + 1], "report": "report"})
                    graph.add_edge(STAGES[-1], END)
                    await graph.compile().ainvoke({"index": 0})
                elif self.settings.workflow == "native":
                    for i in range(len(funcs)):
                        await step(i)
                else:
                    raise ValueError("unknown workflow mode")
        except Exception as exc:  # noqa: BLE001 (job boundary)
            r.update(status="failed", error=f"{type(exc).__name__}: {str(exc)[:200]}")
        r["elapsed_seconds"] = time.perf_counter() - start
        r["provider_requests"] = provider.budget.requests
        r["provider_cost_usd"] = provider.budget.spent if self.settings.mode == "live" else None
        self.persist(r)
        return r


def run_job(run_id):
    settings = Settings()
    return asyncio.run(Workflow(Store(settings.database), settings).execute(run_id))
