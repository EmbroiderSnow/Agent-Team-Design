---
name: workflow-retrospective
description: Analyze Agent Team run reports and evaluation metrics to improve topology, roles, prompts, ownership, validation, and budgets. Use after multiple runs or when conflicts, retries, latency, cost, or reviewer rejection are high.
---

Analyze at least:

- task success and first-pass success
- reviewer rejection and escaped defects
- merge conflicts and ownership violations
- retries by root cause
- human intervention
- p50/p95 latency
- agent count and thread utilization
- token or cost class

Separate workflow defects from task-specific defects. Recommend the smallest change that addresses each repeated failure mode.

Typical mappings:

- high conflict rate → reduce concurrent writers, narrow ownership, define interfaces earlier
- high reviewer rejection → strengthen worker acceptance criteria or add plan review
- high retry rate → classify failures better and stop unchanged retries
- high cost with low utilization → reduce agents or combine adjacent tasks
- high human intervention → improve objective gates or explicitly keep the workflow supervised

Return proposed changes to Skills, `AGENTS.md`, custom agents, scripts, tests, or orchestrator controls. Do not automatically widen autonomy.
