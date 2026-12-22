import asyncio
import base64
import os
import uuid

import httpx
import pytest
from test_core import failed_trace

from agentfix.agents import baseline
from agentfix.config import Settings
from agentfix.github import create_pr
from agentfix.store import Store
from agentfix.workflow import Workflow


def test_langgraph(tmp_path):
    pytest.importorskip("langgraph")
    s = Settings(mode="mock", workflow="langgraph", database=f"sqlite:///{tmp_path / 'graph.db'}")
    store = Store(s.database)
    t = failed_trace(s)
    store.put("trace", t.trace_id, t.model_dump())
    w = Workflow(store, s)
    r, _ = w.new(t.trace_id, "graph")
    result = asyncio.run(w.execute(r["id"]))
    assert result["status"] == "accepted", result.get("error")
    assert result["stage"] == 5


def test_postgres_store():
    url = os.getenv("TEST_POSTGRES_URL")
    if not url:
        pytest.skip("PostgreSQL service not configured")
    store = Store(url)
    key = str(uuid.uuid4())
    assert store.create("test", key, {"healthy": True})
    assert store.get("test", key) == {"healthy": True}


def test_redis_queue():
    url = os.getenv("TEST_REDIS_URL")
    if not url:
        pytest.skip("Redis service not configured")
    from redis import Redis
    from rq import Queue

    from agentfix.workflow import run_job

    conn = Redis.from_url(url)
    q = Queue("agentfix-test-" + str(uuid.uuid4()), connection=conn)
    # Verify enqueue and registry; no production writes or external LLM requests.
    job = q.enqueue(run_job, "not-a-real-run")
    assert q.fetch_job(job.id).id == job.id
    q.empty()


def test_github_mock_transport(monkeypatch):
    monkeypatch.setenv("AGENTFIX_GITHUB_WRITE", "true")
    monkeypatch.setenv("AGENTFIX_GITHUB_REPO", "demo/repo")
    monkeypatch.setenv("AGENTFIX_GITHUB_TOKEN", "fake-test-token")
    old = baseline("customer-support")
    run = {
        "id": str(uuid.uuid4()),
        "status": "accepted",
        "mode": "live",
        "agent_id": "customer-support",
        "baseline_prompt": old,
        "selected_prompt": old + "\nVerify source.",
        "comparison": {"accepted": True},
    }
    requests = []

    def handler(req):
        requests.append((req.method, req.url.path))
        path = req.url.path
        if path.endswith("/repo"):
            result = {"default_branch": "main"}
        elif path.endswith("/pulls") and req.method == "GET":
            result = []
        elif "/git/ref/heads/" in path:
            result = {"object": {"sha": "abc"}}
        elif req.method == "GET" and "/contents/" in path:
            result = {"content": base64.b64encode(old.encode()).decode(), "sha": "file"}
        elif path.endswith("/pulls"):
            result = {"html_url": "https://github.com/demo/repo/pull/1"}
        else:
            result = {}
        return httpx.Response(200, json=result)

    with httpx.Client(base_url="https://api.github.com", transport=httpx.MockTransport(handler)) as c:
        assert create_pr(run, c) == "https://github.com/demo/repo/pull/1"
    assert ("POST", "/repos/demo/repo/git/refs") in requests
    assert sum(method == "PUT" for method, _ in requests) == 2


def test_live_http_contract(monkeypatch):
    import json

    from agentfix.agents import AGENTS
    from agentfix.dataset import load_cases
    from agentfix.evaluation import evaluate
    from agentfix.provider import Provider

    monkeypatch.setenv("OPENAI_API_KEY", "fake-test-only")
    s = Settings(
        mode="live",
        model="test-model",
        judge_model="test-judge",
        optimizer_model="test-optimizer",
        budget=1,
        input_price=1,
        output_price=2,
    )
    case = load_cases("optimization")[0]
    calls = []

    def handler(req):
        data = json.loads(req.content)
        calls.append(data)
        if len(calls) == 1:
            msg = {
                "role": "assistant",
                "content": None,
                "tool_calls": [
                    {
                        "id": "call-1",
                        "type": "function",
                        "function": {
                            "name": AGENTS[case.agent_id]["tool"],
                            "arguments": json.dumps({"reference": case.fixtures["reference"]}),
                        },
                    }
                ],
            }
        else:
            msg = {"role": "assistant", "content": json.dumps(case.fixtures["record"])}
        return httpx.Response(
            200, json={"choices": [{"message": msg}], "usage": {"prompt_tokens": 100, "completion_tokens": 20}}
        )

    real = httpx.AsyncClient
    monkeypatch.setattr(httpx, "AsyncClient", lambda **kw: real(transport=httpx.MockTransport(handler), **kw))

    async def work():
        p = Provider(s)
        o = await p.run(case, baseline(case.agent_id))
        assert evaluate(case, o)["passed"]
        assert o.input_tokens == 200 and o.output_tokens == 40
        assert p.budget.requests == 2 and p.budget.spent > 0

    asyncio.run(work())
    assert calls[1]["messages"][-1]["role"] == "tool"


def test_deepeval_contract(monkeypatch):
    pytest.importorskip("deepeval")
    import json

    from agentfix.dataset import load_cases
    from agentfix.provider import Provider
    from agentfix.schemas import Outcome
    from agentfix.semantic import faithfulness

    monkeypatch.setenv("DEEPEVAL_TELEMETRY_OPT_OUT", "YES")
    monkeypatch.setenv("OPENAI_API_KEY", "fake-only")
    s = Settings(
        mode="live", model="test", judge_model="test", optimizer_model="test", budget=1, input_price=1, output_price=1
    )
    case = load_cases()[0]

    async def work():
        p = Provider(s)

        async def fake_completion(messages, model, tools=None):
            schema = json.loads(messages[0]["content"].split("Schema: ", 1)[1])
            fields = schema.get("properties", {})
            if "truths" in fields:
                result = {"truths": ["verified fact"]}
            elif "claims" in fields:
                result = {"claims": ["verified fact"]}
            elif "verdicts" in fields:
                result = {"verdicts": [{"verdict": "yes", "reason": "supported"}]}
            elif "reason" in fields:
                result = {"reason": "supported"}
            else:
                raise AssertionError(f"Unexpected judge schema {schema}")
            return {"content": json.dumps(result)}, {}, 0

        monkeypatch.setattr(p, "completion", fake_completion)
        result = await faithfulness(p, case, Outcome(answer="verified fact", action="information"))
        assert result["passed"] and result["score"] == 1

    asyncio.run(work())
