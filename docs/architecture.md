# Architecture and design decisions

A modular monolith plus optional RQ worker. HTTP mutations validate schemas and queue improvement jobs. SQLite supports no-service development; PostgreSQL uses JSONB via SQLAlchemy. The record table uses kind/id primary keys and an envelope holding traces, failures, runs, cancellation flags and evaluation results. This is not the fully normalized schema originally proposed.

The native and LangGraph runners share detection, reproduction, optimization, independent validation and reporting stage logic. Completed stages are persisted; mock reruns can skip prior checkpoints. Live resume deliberately blocks until budget reconciliation. Cancel requests take effect between stages.

Reference tools only read deterministic synthetic fixtures. Mandatory policy is a separate system instruction in live mode. Prompt hash and unified diff establish provenance. Candidate selection uses development data; heldout outcomes are not passed to the optimizer.

GitHub writes are explicit and separate. Remote baseline mismatch is rejected. Branch creation and file commits are sequential, not atomic; partial failure needs manual cleanup.

Tradeoffs: compact modules rather than dozens of empty files; OpenAI-compatible HTTP rather than SDK-specific calls; no RL, fine-tuning or voice processing. VoxEval is a separate project.
