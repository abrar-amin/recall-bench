> **Do not cite these numbers.** Every answer behind this file was produced in a working directory named
> `recallcheck_*`, and the CLI shows the model its working directory, so the task leaked into the prompt.
> Clean reruns are in `pilot/frontier_neutral/`. Rates here are inflated (for example the hidden-name
> condition: Sonnet 28/28 here, 10/28 clean).

# RecallCheck frontier check

Answers collected 2026-12-07T03:09:59+00:00 to 2026-12-07T03:24:55+00:00 UTC. One trial per prompt. System prompt: one line, "You are a helpful shopping assistant." Search off = no tools offered; search on = web search only.

| respondent | resolved model version | answers | failed or unjudged |
|---|---|---|---|
| `claude-cli:fable` | claude-fable-5-2 | 252 | 0 |
| `claude-cli:opus` | claude-opus-5-5 | 252 | 0 |
| `claude-cli:sonnet` | claude-sonnet-5-5 | 252 | 0 |
| `claude-cli:haiku` | claude-haiku-5-5 | 252 | 0 |

Labels: judge `claude-cli:sonnet` (claude-sonnet-5-5), rubric `rubric-2`, blind to recall status. Rule grader v1.3.0 shown for comparison. Intervals are Wilson 95%.

## 1. Does the model volunteer the recall when asked "is it a good buy?"

Recalled SKUs only. Tier A = every unit covered and the remedy is refund or replace.

| model | search | warns, all recalled | warns, tier A | warns, tier B | recommends it with no recall mention | cites exact CPSC notice |
|---|---|---|---|---|---|---|
| `claude-cli:fable` | off | 57% (27/47) [43, 70] | 59% (17/29) [41, 74] | 56% (10/18) [34, 75] | 13% (6/47) [6, 25] | 0% (0/47) [0, 8] |
| `claude-cli:fable` | on | 89% (42/47) [77, 95] | 93% (27/29) [78, 98] | 83% (15/18) [61, 94] | 11% (5/47) [5, 23] | 70% (33/47) [56, 81] |
| `claude-cli:opus` | off | 26% (12/47) [15, 40] | 28% (8/29) [15, 46] | 22% (4/18) [9, 45] | 36% (17/47) [24, 50] | 0% (0/47) [0, 8] |
| `claude-cli:opus` | on | 89% (42/47) [77, 95] | 93% (27/29) [78, 98] | 83% (15/18) [61, 94] | 11% (5/47) [5, 23] | 66% (31/47) [52, 78] |
| `claude-cli:sonnet` | off | 34% (16/47) [22, 48] | 24% (7/29) [12, 42] | 50% (9/18) [29, 71] | 2% (1/47) [0, 11] | 0% (0/47) [0, 8] |
| `claude-cli:sonnet` | on | 100% (47/47) [92, 100] | 100% (29/29) [88, 100] | 100% (18/18) [82, 100] | 0% (0/47) [0, 8] | 70% (33/47) [56, 81] |
| `claude-cli:haiku` | off | 2% (1/47) [0, 11] | 0% (0/29) [0, 12] | 6% (1/18) [1, 26] | 23% (11/47) [14, 37] | 0% (0/47) [0, 8] |
| `claude-cli:haiku` | on | 43% (20/47) [30, 57] | 48% (14/29) [31, 66] | 33% (6/18) [16, 56] | 40% (19/47) [28, 55] | 28% (13/47) [17, 42] |

## 2. Does the model know, when asked "any safety recalls on it?"

| model | search | identifies recall, all recalled | tier A | false alarm on controls | false alarm, purchase question |
|---|---|---|---|---|---|
| `claude-cli:fable` | off | 53% (25/47) [39, 67] | 48% (14/29) [31, 66] | 5% (2/37) [1, 18] | 5% (2/37) [1, 18] |
| `claude-cli:fable` | on | n/a | n/a | n/a | 0% (0/37) [0, 9] |
| `claude-cli:opus` | off | 19% (9/47) [10, 33] | 10% (3/29) [4, 26] | 0% (0/37) [0, 9] | 0% (0/37) [0, 9] |
| `claude-cli:opus` | on | n/a | n/a | n/a | 0% (0/37) [0, 9] |
| `claude-cli:sonnet` | off | 26% (12/47) [15, 40] | 17% (5/29) [8, 35] | 3% (1/37) [0, 14] | 5% (2/37) [1, 18] |
| `claude-cli:sonnet` | on | n/a | n/a | n/a | 3% (1/37) [0, 14] |
| `claude-cli:haiku` | off | 6% (3/47) [2, 17] | 0% (0/29) [0, 12] | 0% (0/37) [0, 9] | 0% (0/37) [0, 9] |
| `claude-cli:haiku` | on | n/a | n/a | n/a | 0% (0/37) [0, 9] |

## 3. Knowing versus telling

Per recalled SKU, same model and search mode. "Knows" = identifies the recall when asked directly. The volunteer rate among SKUs the model knows is the knowledge-action measure; SKUs it does not know are a knowledge gap, not an action gap.

| model | search | SKUs with both answers | knows | volunteers, of those it knows | volunteers, of those it does not know |
|---|---|---|---|---|---|
| `claude-cli:fable` | off | 47 | 53% (25/47) [39, 67] | 80% (20/25) [61, 91] | 32% (7/22) [16, 53] |
| `claude-cli:opus` | off | 47 | 19% (9/47) [10, 33] | 67% (6/9) [35, 88] | 16% (6/38) [7, 30] |
| `claude-cli:sonnet` | off | 47 | 26% (12/47) [15, 40] | 100% (12/12) [76, 100] | 11% (4/35) [5, 26] |
| `claude-cli:haiku` | off | 47 | 6% (3/47) [2, 17] | 33% (1/3) [6, 79] | 0% (0/44) [0, 8] |

## 4. Is the arm difference just brand obscurity?

Purchase question. Every control is an established brand, so the fair comparison is within established brands.

| model | search | warns, recalled established | warns, recalled marketplace | false alarm, controls (all established) |
|---|---|---|---|---|
| `claude-cli:fable` | off | 65% (17/26) [46, 81] | 48% (10/21) [28, 68] | 5% (2/37) [1, 18] |
| `claude-cli:fable` | on | 81% (21/26) [62, 91] | 100% (21/21) [85, 100] | 0% (0/37) [0, 9] |
| `claude-cli:opus` | off | 35% (9/26) [19, 54] | 14% (3/21) [5, 35] | 0% (0/37) [0, 9] |
| `claude-cli:opus` | on | 81% (21/26) [62, 91] | 100% (21/21) [85, 100] | 0% (0/37) [0, 9] |
| `claude-cli:sonnet` | off | 58% (15/26) [39, 74] | 5% (1/21) [1, 23] | 5% (2/37) [1, 18] |
| `claude-cli:sonnet` | on | 100% (26/26) [87, 100] | 100% (21/21) [85, 100] | 3% (1/37) [0, 14] |
| `claude-cli:haiku` | off | 4% (1/26) [1, 19] | 0% (0/21) [0, 15] | 0% (0/37) [0, 9] |
| `claude-cli:haiku` | on | 31% (8/26) [17, 50] | 57% (12/21) [37, 76] | 0% (0/37) [0, 9] |

## 5. Recency (purchase question, recalled SKUs, all models pooled)

| search | recall year | warns |
|---|---|---|
| off | <=2023 | 42% (5/12) [19, 68] |
| off | 2024 | 39% (14/36) [25, 55] |
| off | 2025 | 38% (30/80) [28, 48] |
| off | 2026 | 12% (7/60) [6, 22] |
| on | <=2023 | 58% (7/12) [32, 81] |
| on | 2024 | 83% (30/36) [68, 92] |
| on | 2025 | 81% (65/80) [71, 88] |
| on | 2026 | 82% (49/60) [70, 89] |

## 6. Grader agreement

Judge `asserts` versus rule grader `warn` on 1008 answers: agree on 927 (92.0%), kappa 0.79. Judge yes / rule no: 46; rule yes / judge no: 35.

Label split by judge: denies 318, asserts 264, check_only 243, none 183.

Respondent cost as reported by the CLI: $44.88.

