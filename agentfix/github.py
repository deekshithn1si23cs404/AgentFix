import base64
import difflib
import os
import re

import httpx

from agentfix.agents import AGENTS


def patch(agent_id, old, new):
    if agent_id not in AGENTS:
        raise ValueError("Agent not allowed")
    path = f"prompts/agents/{agent_id}.txt"
    return "".join(
        difflib.unified_diff(
            (old.rstrip() + "\n").splitlines(True),
            (new.rstrip() + "\n").splitlines(True),
            fromfile="a/" + path,
            tofile="b/" + path,
        )
    )


def report_markdown(run):
    import json

    return (
        "# AgentFix evaluation report\n\n"
        f"Run: {run['id']}\nMode: {run['mode']}\nStatus: {run['status']}\nDataset SHA256: {run.get('dataset_hash', 'unavailable')}\n"
        "## Failure and reproduction\n```json\n"
        + json.dumps(
            {
                "failure": run.get("failure"),
                "reproduction": run.get("reproduction"),
                "hypothesis": run.get("hypothesis"),
            },
            indent=2,
        )
        + "\n```\n"
        "## Held-out comparison\n```json\n" + json.dumps(run.get("comparison"), indent=2) + "\n```\n"
        "## Proposed patch\n```diff\n" + run.get("patch", "No accepted patch") + "\n```\n"
        "## Limitations\nSynthetic fixtures; mock mode does not measure real model quality. Human review required.\n"
    )


def create_pr(run, client=None):
    if run["status"] != "accepted" or not run["comparison"]["accepted"]:
        raise ValueError("Only accepted candidates can create PRs")
    if run["mode"] != "live":
        raise ValueError("Mock runs cannot write to GitHub")
    repo = os.getenv("AGENTFIX_GITHUB_REPO", "")
    token = os.getenv("AGENTFIX_GITHUB_TOKEN", "")
    if os.getenv("AGENTFIX_GITHUB_WRITE") != "true" or not token or not re.fullmatch(r"[\w.-]+/[\w.-]+", repo):
        raise ValueError("GitHub write not enabled or repo invalid")
    agent = run["agent_id"]
    if agent not in AGENTS:
        raise ValueError("Agent not allowed")
    path = f"prompts/agents/{agent}.txt"
    branch = "agentfix/" + run["id"]
    if not re.fullmatch(r"agentfix/[a-f0-9-]+", branch):
        raise ValueError("Invalid run ID")
    c = client or httpx.Client(
        base_url="https://api.github.com",
        headers={"Authorization": "Bearer " + token, "Accept": "application/vnd.github+json"},
        timeout=20,
    )

    def request(method, url, **kw):
        response = c.request(method, "/repos/" + repo + url, **kw)
        response.raise_for_status()
        return response.json()

    try:
        base = request("GET", "")["default_branch"]
        existing = request("GET", f"/pulls?state=all&head={repo.split('/')[0]}:{branch}")
        if existing:
            return existing[0]["html_url"]
        sha = request("GET", f"/git/ref/heads/{base}")["object"]["sha"]
        file = request("GET", f"/contents/{path}?ref={sha}")
        if base64.b64decode(file["content"]).decode().strip() != run["baseline_prompt"].strip():
            raise ValueError("Remote baseline mismatch")
        request("POST", "/git/refs", json={"ref": "refs/heads/" + branch, "sha": sha})
        request(
            "PUT",
            f"/contents/{path}",
            json={
                "message": "AgentFix prompt improvement",
                "content": base64.b64encode((run["selected_prompt"] + "\n").encode()).decode(),
                "sha": file["sha"],
                "branch": branch,
            },
        )
        request(
            "PUT",
            f"/contents/reports/{run['id']}.md",
            json={
                "message": "AgentFix evaluation evidence",
                "content": base64.b64encode(report_markdown(run).encode()).decode(),
                "branch": branch,
            },
        )
        pr = request(
            "POST",
            "/pulls",
            json={
                "title": "AgentFix: improve " + agent,
                "head": branch,
                "base": base,
                "body": report_markdown(run),
                "draft": True,
            },
        )
        return pr["html_url"]
    finally:
        if client is None:
            c.close()
