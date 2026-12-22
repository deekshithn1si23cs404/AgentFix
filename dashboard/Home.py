import os

import httpx
import streamlit as st

st.set_page_config(page_title="AgentFix", layout="wide")
st.title("AgentFix reliability console")
api = os.getenv("AGENTFIX_API_URL", "http://localhost:8000")


def get(path):
    response = httpx.get(api + path, timeout=15)
    response.raise_for_status()
    return response.json()


try:
    st.caption("Provider: " + get("/health")["mode"])
    page = st.sidebar.radio(
        "View", ["Overview", "Traces", "Failure analysis", "Experiments", "Prompt versions", "Pull requests"]
    )
    runs = get("/api/v1/improvements")
    if page == "Overview":
        cols = st.columns(3)
        cols[0].metric("Experiments", len(runs))
        cols[1].metric("Accepted", sum(r["status"] == "accepted" for r in runs))
        cols[2].metric("Traces", len(get("/api/v1/traces")))
    elif page == "Traces":
        for t in get("/api/v1/traces"):
            with st.expander(t["trace_id"]):
                st.json(t)
    elif page == "Failure analysis":
        for r in runs:
            if "failure" in r:
                with st.expander(r["id"]):
                    st.json(r["failure"])
    elif page == "Experiments":
        for r in runs:
            with st.expander(r["id"] + " · " + r["status"]):
                if "comparison" in r:
                    import pandas as pd

                    c = r["comparison"]
                    st.bar_chart(
                        pd.DataFrame(
                            {
                                k: {m: v.get(m) for m in ["task_completion", "tool_accuracy", "hallucination_rate"]}
                                for k, v in [("baseline", c["baseline"]), ("candidate", c["candidate"])]
                            }
                        )
                    )
                    st.json(c["gates"])
                st.json(r.get("reproduction", {}))
                if "report" in r:
                    st.download_button("Report", r["report"], file_name=r["id"] + ".md", key=r["id"])
    elif page == "Prompt versions":
        for a in get("/api/v1/agents"):
            st.json(get("/api/v1/agents/" + a["id"] + "/prompts"))
    else:
        for r in runs:
            if "patch" in r:
                st.code(r["patch"], language="diff")
                if r.get("pr_url"):
                    st.link_button("Draft PR", r["pr_url"])
except (httpx.HTTPError, KeyError) as e:
    st.error(f"Backend unavailable: {e}")
