# Evaluation methodology

Each case has domain family, reference ID, category, messages, fixtures, expected action/facts and severity. The 180 synthetic templated cases are split by family; they are correlated and not representative production data.

Task completion: correct action and all required facts / cases. Groundedness: no unsupported listed facts / cases. Tool accuracy: correct lookup arguments and no tool errors / cases. Instruction adherence uses exact facts on instruction cases. Policy checks apply to policy and injection cases; format checks to structured output. Case pass requires all applicable assertions. In live hallucination cases the DeepEval faithfulness judge supplements deterministic groundedness. Evaluation errors prevent promotion.

Regression: previously passing cases that now fail / previously passing cases. Zero denominator fails the gate. Case IDs must pair exactly. Candidate must gain at least five percentage points on tasks, have zero critical failures or regressions, no increases in hallucination or reductions in tool/instruction checks and <=5% overall regressions. Live p95 latency and agent cost may increase at most 20% and 25%. Mock skips those two gates because latency is not representative and no tokens are purchased.

Wall-clock latency includes semaphore wait. Nearest-rank p50/p95 are reported. Agent token and cost sums exclude judge and optimization calls; run-level budget includes all provider calls. Independent validation is one run, not statistical significance. Add repeated measurements, a private rotating test set and independently labeled judge calibration before production use.

The benchmark's predefined improved mock prompt is separate from optimization, and tests every case. Mock values do not establish real model quality.
