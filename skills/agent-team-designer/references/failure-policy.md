# Failure policy

## Retryable

- transient tool or network failure
- agent process interruption with preserved task state
- flaky test confirmed by an existing retry policy
- temporary dependency or service unavailability

## Non-retryable

- ambiguous or contradictory acceptance criteria
- permission boundary violation
- deterministic test failure caused by the proposed change
- write ownership conflict
- invalid or missing required input
- security or data-loss concern requiring human judgment

## Rules

- Default per-task retries: 0 or 1.
- Default total workflow retries: 2.
- Never retry the same unchanged prompt after a deterministic failure.
- A retry must include new evidence or a narrowed corrective instruction.
- Preserve failed workspaces for diagnosis when safe.
- On repeated conflict, serialize writers or replan; do not increase concurrency.
