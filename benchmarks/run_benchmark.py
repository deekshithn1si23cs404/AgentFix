import asyncio
import json
import platform
import time
from datetime import UTC, datetime

from agentfix.agents import AGENTS, DIRECTIVES, baseline
from agentfix.config import ROOT, Settings
from agentfix.dataset import load_cases
from agentfix.evaluation import compare, evaluate_cases
from agentfix.provider import Provider


async def main():
    results = []
    heldout_ids = {c.id for c in load_cases("heldout")}
    for concurrency in [1, 5, 10]:
        p = Provider(Settings(mode="mock", concurrency=concurrency))
        started = time.perf_counter()
        base = []
        candidate = []
        for agent in AGENTS:
            cases = load_cases(agent_id=agent)
            base += await evaluate_cases(p, cases, baseline(agent))
            candidate += await evaluate_cases(p, cases, baseline(agent) + "\n" + "\n".join(DIRECTIVES))
        elapsed = time.perf_counter() - started
        results.append(
            {
                "concurrency": concurrency,
                "executions": len(base) + len(candidate),
                "elapsed_seconds": elapsed,
                "throughput_cases_per_second": (len(base) + len(candidate)) / elapsed,
                "all_splits": compare(base, candidate),
                "heldout": compare(
                    [r for r in base if r["case_id"] in heldout_ids],
                    [r for r in candidate if r["case_id"] in heldout_ids],
                ),
            }
        )
    data = {
        "mode": "mock",
        "model": "mock-v1",
        "timestamp": datetime.now(UTC).isoformat(),
        "python": platform.python_version(),
        "platform": platform.platform(),
        "dataset": json.loads((ROOT / "datasets" / "manifest.json").read_text()),
        "runs": results,
        "limitations": "Local simulated provider; no external LLM calls, token or cost measurements. Candidate is a predefined mock directive set, not trained or optimized by a real model.",
    }
    out = ROOT / "benchmarks" / "results"
    out.mkdir(exist_ok=True)
    (out / "mock.json").write_text(json.dumps(data, indent=2) + "\n")
    lines = [
        "# Measured mock benchmark",
        "",
        "Synthetic functional benchmark only; NOT live model-quality evidence.",
        "",
        "| Concurrency | Executions | Throughput/s | Heldout task baseline | Heldout task candidate | Regression |",
        "|---:|---:|---:|---:|---:|---:|",
    ]
    for r in results:
        c = r["heldout"]
        lines.append(
            f"| {r['concurrency']} | {r['executions']} | {r['throughput_cases_per_second']:.1f} | {c['baseline']['task_completion']:.1%} | {c['candidate']['task_completion']:.1%} | {c['regression_rate']:.1%} |"
        )
    (out / "mock.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    asyncio.run(main())
