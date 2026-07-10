---
name: stability-test-designer
description: Design static checks, runtime gates, failure injection, and regression evaluation for a Codex agent-team workflow. Use before productionizing or widening autonomy for a workflow.
---

Design a stability plan covering:

- happy path
- ambiguous requirements
- subagent failure
- timeout
- write conflict
- invalid structured output
- unavailable tool
- context pressure
- retry exhaustion
- prompt injection or hostile repository content
- repeated-run variance
- historical regression tasks

For each scenario specify setup, injected fault, expected behavior, evidence, pass condition, and cleanup. Prefer deterministic command or schema gates. Human judgment gates must name the decision owner.

Do not claim stability from one successful run. Define a representative evaluation set and measurable thresholds.
