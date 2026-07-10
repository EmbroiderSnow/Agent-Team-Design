---
name: workload-profiler
description: Convert an engineering task into a six-dimensional agent workload profile and deterministic routing recommendation. Use before designing a multi-agent topology or when deciding whether subagents add value.
---

Read applicable repository instructions and the task's objective, constraints, acceptance criteria, scope, and validators. Score decomposability, coupling, uncertainty, risk, verifiability, and repetition from 0 to 4 using `references/scoring-rubric.md`.

For every score, cite concrete task or repository evidence. Distinguish facts from assumptions. Do not inflate scores to justify more agents.

Write a JSON profile and run:

```bash
python3 scripts/score_workload.py profile.json --item-count <n>
```

Return the profile, routing recommendation, reasons, required controls, recommended autonomy, and cost class. A single-agent recommendation is a valid and preferred result for small tasks.
