# Judge agreement

Primary judge `claude-cli:sonnet`, rubric `rubric-2`. Fixed random sample of 400 judged answers (seed 29) from `results/frontier_neutral`. Each other judge labels the same answers with the same rubric, blind to recall status.

| second judge | n | same 4-way label | kappa (4-way) | same warn / no-warn | kappa (warn) |
|---|---|---|---|---|---|
| `claude-cli:opus` | 400 | 399/400 | 0.996 | 400/400 | 1.000 |
| `claude-cli:fable` | 400 | 400/400 | 1.000 | 400/400 | 1.000 |

Disagreements with `claude-cli:opus` (primary -> second): check_only->denies 1.
Disagreements with `claude-cli:fable` (primary -> second): .
Primary judge's label mix in the sample: asserts 190, none 140, denies 50, check_only 20.
All three judges are Claude models, so this shows the labels do not depend on which Claude model applies the rubric. It does not replace human labels.
