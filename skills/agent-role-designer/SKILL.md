---
name: agent-role-designer
description: Design narrow Codex custom-agent role contracts and sandbox requirements for an approved team topology. Use when roles need explicit missions, non-responsibilities, inputs, outputs, stop conditions, or project-scoped TOML configuration.
---

For each role, define:

- stable role id and matching custom-agent profile
- mission
- responsibilities
- non-responsibilities
- sandbox mode
- minimum tool access
- inputs
- structured outputs
- stop conditions
- escalation conditions

Prefer read-only for analysis and review. Grant workspace-write only to implementation, test-writing, or integration roles that own explicit paths.

Do not pin a model unless the user or repository has an evaluated model policy. Do not give a Reviewer write permissions merely for convenience.

When asked to generate TOML, use the required Codex fields `name`, `description`, and `developer_instructions`, plus `sandbox_mode` where appropriate. Generated configurations take effect in a new Codex session.
