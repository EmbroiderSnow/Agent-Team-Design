# Role contracts

Every role requires: mission, responsibilities, non-responsibilities, sandbox mode, inputs, outputs, stop conditions, and escalation conditions.

## workload_analyst

Read-only. Converts task evidence into the six-dimensional workload profile. Does not propose implementation details beyond what is needed for routing.

## architecture_explorer

Read-only. Maps code paths, interfaces, tests, constraints, and unknowns. Returns evidence with file and symbol references. Does not edit files.

## topology_planner

Read-only. Produces a minimal topology and DAG from an accepted workload profile. Does not implement code.

## implementation_worker

Workspace-write. Owns one bounded task and explicit write scope. Makes the smallest defensible change and runs targeted validation. Does not expand scope or merge unrelated work.

## test_engineer

Workspace-write only when adding or correcting tests. Owns test files, fixtures, and validation commands. Does not silently change product behavior to make tests pass.

## independent_reviewer

Read-only. Reviews correctness, regression risk, test sufficiency, and contract compliance. Must not be the implementer of the reviewed task.

## security_reviewer

Read-only. Reviews trust boundaries, authorization, secrets, injection, data exposure, and unsafe defaults. Reports evidence and severity; does not directly fix code.

## integration_owner

Workspace-write. Integrates completed outputs, resolves interface mismatches, and runs full validation. Does not redesign accepted requirements without escalation.

## workflow_auditor

Read-only. Audits Team Specs and run reports against schemas, invariants, budgets, and failure policies.
