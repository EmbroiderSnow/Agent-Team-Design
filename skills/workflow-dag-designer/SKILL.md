---
name: workflow-dag-designer
description: Convert an approved topology and role set into an executable task DAG with dependencies, ownership, timeouts, retries, and output contracts. Use before running a multi-agent workflow.
---

Create the smallest DAG that preserves required ordering.

Each task must define:

- unique id
- assigned agent id
- objective
- dependencies
- read scope
- write scope
- acceptance criteria
- output contract
- timeout
- retry limit

DAG rules:

- no cycles or self-dependencies
- no unknown agent or task references
- no concurrent overlapping writers
- exploration completes before decisions that depend on it
- integration waits for all producer tasks
- review waits for the implementation it reviews
- high-risk approval follows deterministic validation and independent review

Avoid splitting a task when the handoff is more complex than the work.
