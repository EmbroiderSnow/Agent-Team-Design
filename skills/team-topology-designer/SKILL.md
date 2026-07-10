---
name: team-topology-designer
description: Select and justify a bounded Codex agent-team topology from an accepted workload profile. Use to choose single-agent, explore-plan-execute, parallel specialists, review-revise, high-risk gated, or batch patterns.
---

Use `references/topology-catalog.md`. Produce no roles until the topology is selected.

Required output:

- selected topology
- rejected alternatives and reasons
- logical execution waves
- maximum agents and threads
- write-isolation strategy
- merge owner
- review and approval requirements
- stop and replan conditions

Reject concurrent writers when coupling is high or ownership is ambiguous. Keep nesting depth at 1 by default.
