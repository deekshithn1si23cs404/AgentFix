import asyncio
import hmac
import uuid
from concurrent.futures import ThreadPoolExecutor

from fastapi import Depends, FastAPI, Header, HTTPException, Request
from fastapi.responses import HTMLResponse, PlainTextResponse, Response
from prometheus_client import CONTENT_TYPE_LATEST, Counter, generate_latest

from agentfix.agents import AGENTS, baseline
from agentfix.config import ROOT, Settings
from agentfix.dataset import load_cases
from agentfix.evaluation import evaluate
from agentfix.github import create_pr
from agentfix.provider import Provider
from agentfix.schemas import AgentExecute, EvaluationRequest, ImprovementRequest, Trace
from agentfix.security import redact
from agentfix.store import Store
from agentfix.workflow import Workflow, run_job

settings = Settings()
store = Store(settings.database)
pool = ThreadPoolExecutor(max_workers=2)
requests = Counter("agentfix_http_requests", "HTTP requests", ["method", "status"])
app = FastAPI(title="AgentFix", version="0.1.0")


@app.middleware("http")
async def limits(request: Request, call_next):
    if request.method in {"POST", "PUT", "PATCH"} and len(await request.body()) > 1_000_000:
        return Response("Request too large", status_code=413)
    response = await call_next(request)
    requests.labels(request.method, str(response.status_code)).inc()
    return response


def auth(x_api_key: str = Header(default="")):
    if settings.api_key and not hmac.compare_digest(x_api_key, settings.api_key):
        raise HTTPException(401, "Invalid API key")


def get(kind, id):
    value = store.get(kind, id)
    if value is None:
        raise HTTPException(404, "Not found")
    return value


def enqueue(rid):
    if settings.queue == "rq":
        from redis import Redis
        from rq import Queue

        Queue("agentfix", connection=Redis.from_url(settings.redis_url)).enqueue(
            run_job, rid, job_id=rid, job_timeout=settings.deadline_seconds + 30
        )
    else:
        pool.submit(lambda: asyncio.run(Workflow(store, settings).execute(rid)))


@app.get("/health")
def health():
    return {"status": "ok", "mode": settings.mode}


@app.get("/ready")
def ready():
    try:
        with store.engine.connect() as conn:
            from sqlalchemy import text

            conn.execute(text("SELECT 1"))
        if settings.queue == "rq":
            from redis import Redis

            Redis.from_url(settings.redis_url).ping()
    except Exception:  # noqa: BLE001 (readiness boundary)
        raise HTTPException(503, "Dependency unavailable")
    return {"status": "ready"}


@app.get("/metrics")
def metrics():
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)


@app.get("/api/v1/agents")
def agents():
    return [{"id": key, **val, "prompt": baseline(key)} for key, val in AGENTS.items()]


@app.get("/api/v1/cases")
def cases():
    return [c.model_dump(exclude={"expected"}) for c in load_cases("optimization")]


@app.post("/api/v1/agents/{agent_id}/execute", dependencies=[Depends(auth)])
async def execute(agent_id: str, body: AgentExecute):
    case = next((c for c in load_cases("optimization", agent_id) if c.id == body.case_id), None)
    if not case:
        raise HTTPException(404, "Case not found")
    p = Provider(settings)
    t = Trace(
        trace_id=str(uuid.uuid4()),
        agent_id=agent_id,
        prompt=baseline(agent_id),
        model=settings.model or "mock-v1",
        case=case,
        outcome=await p.run(case, baseline(agent_id)),
        mode=settings.mode,
    )
    store.put("trace", t.trace_id, redact(t.model_dump()))
    return t


@app.post("/api/v1/traces", dependencies=[Depends(auth)])
def ingest(trace: Trace):
    if trace.agent_id != trace.case.agent_id or trace.case.split == "heldout":
        raise HTTPException(422, "Agent mismatch or held-out case")
    val = redact(trace.model_dump())
    if not store.create("trace", trace.trace_id, val) and store.get("trace", trace.trace_id) != val:
        raise HTTPException(409, "Trace ID conflict")
    return {"trace_id": trace.trace_id}


@app.post("/api/v1/traces/import", dependencies=[Depends(auth)])
async def import_traces(request: Request):
    try:
        traces = [
            Trace.model_validate_json(line) for line in (await request.body()).decode().splitlines() if line.strip()
        ]
    except ValueError:
        raise HTTPException(422, "Invalid JSONL")
    return [ingest(t) for t in traces]


@app.get("/api/v1/traces")
def traces(limit: int = 100, offset: int = 0):
    return store.list("trace", min(max(limit, 1), 100), max(offset, 0))


@app.get("/api/v1/traces/{id}")
def trace(id: str):
    return get("trace", id)


@app.post("/api/v1/traces/{id}/detect", dependencies=[Depends(auth)])
def detect(id: str):
    t = Trace.model_validate(get("trace", id))
    result = evaluate(t.case, t.outcome)
    store.put("failure", id, {"trace_id": id, **result})
    return result


@app.get("/api/v1/failures")
def failures():
    return store.list("failure")


@app.post("/api/v1/failures/{id}/replay", dependencies=[Depends(auth)])
async def replay(id: str):
    t = Trace.model_validate(get("trace", id))
    p = Provider(settings)
    return {"recorded": evaluate(t.case, t.outcome), "rerun": evaluate(t.case, await p.run(t.case, t.prompt))}


@app.post("/api/v1/improvements", status_code=202, dependencies=[Depends(auth)])
def improve(body: ImprovementRequest):
    get("trace", body.trace_id)
    try:
        r, created = Workflow(store, settings).new(body.trace_id, body.idempotency_key)
    except ValueError as e:
        raise HTTPException(409, str(e))
    if created:
        enqueue(r["id"])
    return r


@app.get("/api/v1/improvements")
def improvements(limit: int = 100, offset: int = 0):
    return store.list("run", min(max(limit, 1), 100), max(offset, 0))


@app.get("/api/v1/improvements/{id}")
def improvement(id: str):
    return get("run", id)


@app.post("/api/v1/improvements/{id}/cancel", dependencies=[Depends(auth)])
def cancel(id: str):
    get("run", id)
    store.put("cancel", id, {"requested": True})
    return {"requested": True}


@app.get("/api/v1/agents/{id}/prompts")
def prompts(id: str):
    if id not in AGENTS:
        raise HTTPException(404, "Agent not found")
    return {
        "baseline": baseline(id),
        "candidates": [
            {"run_id": r["id"], "prompt": r["selected_prompt"], "status": r["status"]}
            for r in store.list("run")
            if r.get("agent_id") == id and "selected_prompt" in r
        ],
    }


@app.get("/api/v1/reports/{id}", response_class=PlainTextResponse)
def report(id: str):
    return get("run", id).get("report", "Report not yet available")


@app.post("/api/v1/improvements/{id}/pull-request", dependencies=[Depends(auth)])
def pr(id: str):
    if not settings.api_key:
        raise HTTPException(403, "Configure API authentication before remote writes")
    r = get("run", id)
    if r.get("pr_url"):
        return {"url": r["pr_url"]}
    try:
        url = create_pr(r)
    except ValueError as e:
        raise HTTPException(422, str(e))
    r["pr_url"] = url
    store.put("run", id, r)
    return {"url": url}


@app.get("/", response_class=HTMLResponse)
def dashboard():
    return (ROOT / "dashboard" / "index.html").read_text()


async def execute_evaluation(id, body):
    from agentfix.evaluation import evaluate_cases, summarize

    try:
        provider = Provider(settings)
        rows = await evaluate_cases(provider, load_cases(body.split, body.agent_id), body.prompt)
        store.put(
            "evaluation",
            id,
            {"id": id, "status": "completed", "mode": settings.mode, "metrics": summarize(rows), "rows": rows},
        )
    except Exception as exc:  # noqa: BLE001 (job boundary)
        store.put("evaluation", id, {"id": id, "status": "failed", "error": type(exc).__name__})


@app.post("/api/v1/evaluations", status_code=202, dependencies=[Depends(auth)])
def start_evaluation(body: EvaluationRequest):
    id = str(uuid.uuid4())
    store.put("evaluation", id, {"id": id, "status": "queued", "mode": settings.mode})
    pool.submit(lambda: asyncio.run(execute_evaluation(id, body)))
    return {"id": id, "status": "queued"}


@app.get("/api/v1/evaluations/{id}")
def evaluation_result(id: str):
    return get("evaluation", id)
