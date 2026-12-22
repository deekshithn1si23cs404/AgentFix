# Interview guide

1. Why paired evaluation? Compare versions on identical scenarios to measure change and case-level regressions.
2. Why split by scenario family? Near duplicates across splits inflate confidence; family grouping reduces leakage.
3. Why freeze the candidate? Using heldout failures to optimize destroys independent validation.
4. Why rules and a judge? Deterministic policy/tool assertions give strong objective signals; semantic judges help wording but can be biased.
5. Is live replay deterministic? No; recorded-output reevaluation is deterministic, live model sampling may vary.
6. Why prompt-only? A limited, auditable scope; infra and tool implementation issues require separate fixes.
7. Why LangGraph? Explicit node routing and shared state; this implementation uses application-level stage checkpoints.
8. Why RQ? Long-running model work should not hold HTTP requests.
9. What is idempotency? Identical input key maps to the same run; a conflicting trace is rejected.
10. Why hard gates? Average quality can rise while critical behaviors degrade.
11. What do mock metrics prove? Functional workflow, metric calculations and local throughput, not real model improvement.
12. Next steps? A private test set, calibrated judge, robust leases, atomic publishing, per-model billing accounting and secure tenancy.
