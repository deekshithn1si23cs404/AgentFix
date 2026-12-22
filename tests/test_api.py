import time

from fastapi.testclient import TestClient

from agentfix import main
from agentfix.config import Settings
from agentfix.store import Store


def test_api_end_to_end(tmp_path, monkeypatch):
    settings = Settings(database=f"sqlite:///{tmp_path / 'api.db'}", mode="mock", api_key="secret", workflow="native")
    monkeypatch.setattr(main, "settings", settings)
    monkeypatch.setattr(main, "store", Store(settings.database))
    with TestClient(main.app) as c:
        assert c.get("/health").json()["mode"] == "mock"
        assert c.get("/ready").status_code == 200
        assert c.get("/").status_code == 200
        assert c.get("/metrics").status_code == 200
        cases = c.get("/api/v1/cases").json()
        case = next(
            x
            for x in cases
            if x["agent_id"] == "customer-support"
            and x["category"] == "tool_call"
            and "only source" not in x["messages"][0]["content"]
        )
        url = "/api/v1/agents/customer-support/execute"
        assert c.post(url, json={"case_id": case["id"]}).status_code == 401
        h = {"X-API-Key": "secret"}
        t = c.post(url, json={"case_id": case["id"]}, headers=h).json()
        assert c.post("/api/v1/traces", json=t, headers=h).status_code == 200
        assert c.post("/api/v1/traces/" + t["trace_id"] + "/detect", headers=h).json()["passed"] is False
        body = {"trace_id": t["trace_id"], "idempotency_key": "api-test"}
        res = c.post("/api/v1/improvements", json=body, headers=h)
        assert res.status_code == 202
        rid = res.json()["id"]
        assert c.post("/api/v1/improvements", json=body, headers=h).json()["id"] == rid
        for _ in range(100):
            r = c.get("/api/v1/improvements/" + rid).json()
            if r["status"] == "accepted" and "report" in r:
                break
            time.sleep(0.05)
        assert r["status"] == "accepted"
        assert c.get("/api/v1/reports/" + rid).status_code == 200
        assert c.post("/api/v1/improvements/" + rid + "/pull-request", headers=h).status_code == 422
