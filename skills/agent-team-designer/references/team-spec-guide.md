# Team Spec field guide

`task` states the user-visible goal and acceptance criteria.

`workload_profile` records evidence-based routing inputs. Scores are not performance metrics.

`topology` controls concurrency, nesting, write isolation, and integration ownership.

`agents` are role contracts. Agent ids are workflow-local; `profile` should match a configured custom agent where possible.

`tasks` form a DAG. Dependencies are task ids. Write scopes are ownership claims, not merely files expected to change.

`gates` block downstream progress when required. A human approval gate must be satisfied by an actual person.

`failure_policy` prevents unlimited or unchanged retries.

`budget` is a hard planning bound. The runner should not silently add agents beyond it.
