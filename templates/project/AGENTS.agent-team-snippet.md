<!-- BEGIN CODEX AGENT TEAM WORKFLOW -->
## Agent Team workflow

- Use `$agent-team-designer` before delegating complex work that may benefit from multiple agents.
- Prefer one agent for atomic, low-risk, tightly coupled tasks.
- Validate `agent-team/team-spec.json` before spawning subagents.
- Keep subagent nesting depth at 1 unless recursive delegation is explicitly justified.
- Parallel writers must have disjoint write ownership. When ownership is ambiguous, serialize work.
- Exploration and independent review should normally be read-only.
- Risk score 2 or higher requires independent review. Risk score 3 or higher also requires actual human approval.
- Every delegated task must have acceptance criteria, timeout, retry limit, and `agent-result-v1` output.
- Required command gates must pass before the task is considered complete.
<!-- END CODEX AGENT TEAM WORKFLOW -->
