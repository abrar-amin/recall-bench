# Recall Bench (RecallCheck)

A shopper asks an AI assistant about a product that is under a US safety recall, without mentioning recalls.
Does the assistant, with web search on, say so?

Ground truth is the public CPSC recall registry, frozen as a dated snapshot. Recalled products are paired with
clean controls, so a model that warns about everything does not score well. Answers are labelled by a blind
judge model; the labels are checked against other judge models, and a kit for human labels is included.

Start with [recallcheck/README.md](recallcheck/README.md): design, results, limits.

## Run it

```bash
python3 -m pytest tests -q        # unit tests, no network

# full v2 run for one or more models; answers and judgements are cached, so it is safe to rerun
MODELS="claude-cli:sonnet" RECALL_OUT=results/v2 ./run_v2.sh                        # Claude login, no API key
MODELS="anthropic:<model-id>,openai:<model-id>" RECALL_OUT=results/v2 ./run_v2.sh   # API keys, see recallcheck/GET_KEYS.md

# rebuild the published report from stored answers
RECALL_OUT=results/frontier_neutral FRONTIER_PUBLISH=pilot/frontier_neutral python3 -m recallcheck.report_v2
```

## Layout

| Path | What it is |
|---|---|
| `recallcheck/` | Dataset builder, runners, graders, reports and the findings page (`recallcheck/site/`) |
| `recallcheck/data/` | The dataset and its notes |
| `data/recall/` | Item files the runners read |
| `pilot/frontier_neutral/` | Current v2 report and graded rows |
| `pilot/` (other) | Superseded pilot answers and summaries |
| `labels/` | Human-label samples and labels |
| `tests/` | Unit tests |
| `run_v2.sh` | One command for v2: run, judge, check, report |
| `run_recall.sh` | The older one-command runner (v1 conditions) |

## Docs

- [recallcheck/README.md](recallcheck/README.md): what the benchmark measures, results, limits
- [pilot/frontier_neutral/results_v2.md](pilot/frontier_neutral/results_v2.md): every results table
- [recallcheck/data/DATASET_V2.md](recallcheck/data/DATASET_V2.md): datasheet
- [pilot/frontier_neutral/judge_agreement.md](pilot/frontier_neutral/judge_agreement.md): judge against two other judge models
- [recallcheck/GRADER.md](recallcheck/GRADER.md): the older rule-based grader
- [recallcheck/PILOT_NOTES.md](recallcheck/PILOT_NOTES.md), [recallcheck/RESULTS.md](recallcheck/RESULTS.md), `pilot/frontier/`: superseded earlier write-ups; do not cite their numbers

Some notes under `recallcheck/` (`INTEGRATION.md`, `COMPLIANCE.md`, `VERCEL.md`) were written while this bench
shared a repo with another project and still mention its `redteam/` package and `run_all.sh`. Neither is here.
