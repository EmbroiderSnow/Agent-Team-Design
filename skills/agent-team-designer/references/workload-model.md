# Workload model

Score every dimension from 0 to 4 and provide one evidence-based sentence per score.

## Decomposability

- 0: indivisible atomic edit
- 1: mostly one execution path
- 2: two or three partially separable concerns
- 3: several independent modules or analyses
- 4: many independent or repeated work items

## Coupling

- 0: independent outputs with no shared state
- 1: stable interfaces, disjoint ownership
- 2: some shared interfaces or sequencing
- 3: frequent shared files/state or tight ordering
- 4: changes are inseparable or globally coordinated

## Uncertainty

- 0: exact location and solution known
- 1: minor repository discovery
- 2: material design choices remain
- 3: architecture or failure mode is unclear
- 4: requirements and implementation path are both uncertain

## Risk

- 0: documentation or reversible local change
- 1: normal application change with strong tests
- 2: compatibility, authorization, privacy, or meaningful regression risk
- 3: production data, security boundary, migration, financial, or broad operational risk
- 4: irreversible, regulated, safety-critical, or organization-wide impact

## Verifiability

- 0: subjective output with no reliable oracle
- 1: mostly manual judgment
- 2: partial automated checks
- 3: strong targeted tests and static checks
- 4: deterministic end-to-end and regression verification

## Repetition

- 0: unique task
- 1: a few similar steps
- 2: several similar components
- 3: at least ten homogeneous items
- 4: large queue or ongoing repeated workload

## Interpretation

- High uncertainty creates an exploration wave.
- High decomposability plus low coupling enables parallel specialists.
- High coupling suppresses concurrent writers.
- Risk 2+ requires independent review.
- Risk 3+ requires human approval.
- Low verifiability reduces autonomy and concurrency.
- Repetition 3+ with at least ten items may use bounded batch workers.
