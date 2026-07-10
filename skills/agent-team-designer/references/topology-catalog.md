# Topology catalog

## single-agent

Use when the task is atomic, low risk, low uncertainty, and strongly bounded. One agent plans, edits, and validates. Do not create ceremonial reviewer agents.

## plan-execute-review

Use as the conservative default. A planner or parent defines the plan, a worker implements, and an independent reviewer checks the result.

## explore-plan-execute

Use when code paths, requirements, or failure modes are unclear. One or more read-only explorers gather evidence in parallel. The parent synthesizes one plan before any writer starts.

## parallel-specialists

Use only when tasks have disjoint ownership and stable interfaces. Assign each writer an explicit path or subsystem. Add an integration owner after all branches complete.

## generate-review-revise

Use for a focused task with meaningful risk. A worker generates the change, a read-only reviewer produces findings, and the worker performs one bounded revision pass.

## high-risk-gated

Use for security boundaries, data migrations, high-impact compatibility work, or production-sensitive changes. Include exploration, implementation, independent technical review, deterministic tests, and human approval.

## batch-workers

Use for ten or more homogeneous items. Prefer structured row inputs and outputs. Set a strict concurrency cap and per-item timeout. Aggregate failures instead of repeatedly restarting the full batch.

## Selection discipline

Do not select a topology because a role exists. Select roles only after the topology is justified by the workload profile.
