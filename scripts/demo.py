import asyncio
import json
import uuid

from agentfix.agents import AGENTS, baseline
from agentfix.config import Settings
from agentfix.dataset import load_cases
from agentfix.evaluation import evaluate
from agentfix.provider import Provider
from agentfix.schemas import Trace
from agentfix.store import Store
from agentfix.workflow import Workflow


async def demo(settings=None):
    settings = settings or Settings()
    store = Store(settings.database)
    workflow = Workflow(store, settings)
    results = []
    for agent in AGENTS:
        provider = Provider(settings)
        prompt = baseline(agent)
        for c in load_cases("optimization", agent):
            o = await provider.run(c, prompt)
            if not evaluate(c, o)["passed"]:
                break
        t = Trace(
            trace_id=str(uuid.uuid4()),
            agent_id=agent,
            prompt=prompt,
            model=settings.model or "mock-v1",
            case=c,
            outcome=o,
            mode=settings.mode,
        )
        store.put("trace", t.trace_id, t.model_dump())
        r, _ = workflow.new(t.trace_id, str(uuid.uuid4()))
        results.append(await workflow.execute(r["id"]))
    return results


if __name__ == "__main__":
    runs = asyncio.run(demo())
    for run in runs:
        print(
            json.dumps(
                {
                    "id": run["id"],
                    "agent": run.get("agent_id"),
                    "status": run["status"],
                    "comparison": run.get("comparison"),
                    "error": run.get("error"),
                },
                indent=2,
            )
        )
    assert all(r["status"] == "accepted" for r in runs), "Demo did not accept all mock candidates"
