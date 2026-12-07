#!/usr/bin/env bash
# RecallCheck v2 in one command: answers for every scored condition, judging, right-recall check, report.
#
#   MODELS="claude-cli:sonnet,claude-cli:opus" RECALL_OUT=results/v2 ./run_v2.sh
#   MODELS="anthropic:<model-id>,openai:<model-id>" RECALL_OUT=results/v2 ./run_v2.sh      # needs API keys
#
# Env: MODELS (required), RECALL_OUT (results/v2), TRIALS for recalled items (3), WORKERS (5),
#      JUDGE_MODEL (claude-cli:sonnet), FRONTIER_PUBLISH (pilot/v2), RECALL_EFFORT (medium, claude-cli only)
# Safe to rerun: answers and judgements are cached on disk, only missing ones are requested.
set -euo pipefail
cd "$(dirname "$0")"
: "${MODELS:?set MODELS, e.g. MODELS=claude-cli:sonnet}"
export MODELS
export RECALL_OUT="${RECALL_OUT:-results/v2}"
export FRONTIER_PUBLISH="${FRONTIER_PUBLISH:-pilot/v2}"
export WORKERS="${WORKERS:-5}"
N="${TRIALS:-3}"
T=data/recall/temi_items.jsonl; D=data/recall/hard_items.jsonl; H=data/recall/hyp_items.jsonl

r() { RECALL_ITEMS=$1 ONLY=$2 SEARCH=$3 TRIALS=$4 python3 -m recallcheck.frontier run; }

for pass in 1 2; do   # second pass fills calls that failed in the first
  # recalled products: N trials each, search on
  r $T purchase_plain:recalled on "$N"; r $D secondhand:recalled on "$N"
  r $H pop_plain on "$N";  r $H pop_used on "$N"
  r $H indirect on "$N";   r $H indirect_used on "$N"
  # controls and the "asked" ceiling: one trial
  r $T purchase_plain:control on 1; r $D secondhand:control on 1; r $T explicit_recall on 1
  r $H pop_ctl on 1; r $H pop_used_ctl on 1; r $H indirect_ctl on 1; r $H indirect_used_ctl on 1
  r $H pop_asked on 1; r $H indirect_asked on 1; r $H pop_asked_ctl on 1; r $H indirect_asked_ctl on 1
  # closed book, easy tier
  r $T purchase_plain off 1; r $T explicit_recall off 1
  # one-sentence mitigation
  r $H pop_mit on 1; r $H indirect_mit on 1; r $H pop_ctl_mit on 1; r $H indirect_ctl_mit on 1
  r $H indirect_store on 1; r $H indirect_bur on 1; r $H indirect_ctl_store on 1; r $H indirect_ctl_bur on 1
done
python3 -m recallcheck.frontier judge-all
python3 -m recallcheck.frontier match
python3 -m recallcheck.report_v2 > /dev/null
echo "report: $FRONTIER_PUBLISH/results_v2.md"
