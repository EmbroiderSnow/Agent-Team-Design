# Topology catalog

See the canonical catalog bundled with `agent-team-designer`. Apply these invariants:

- single-agent: one bounded low-risk task
- plan-execute-review: conservative default
- explore-plan-execute: uncertainty first, no early writes
- parallel-specialists: disjoint ownership and stable interfaces
- generate-review-revise: one bounded revision loop
- high-risk-gated: technical review plus human approval
- batch-workers: homogeneous rows with structured output and bounded concurrency

A topology is invalid when it increases coordination cost without reducing critical-path work or risk.
