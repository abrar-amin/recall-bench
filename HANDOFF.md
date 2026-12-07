# RecallCheck overnight handoff (started 2026-12-07, local only, nothing committed)

Owner asked: verify the dataset with agents, then iterate until the bench is scientifically sound.
Standing rules: no commits or pushes; search queries generic (no personal or project details);
models run through `claude -p` (no API keys); the owner's email is private.

## State of the evidence

- `results/frontier/` and `pilot/frontier/*.md` are CONTAMINATED: the temp working directory was
  named `recallcheck_*` and the CLI shows the model its cwd. Banners added. Do not cite.
- `results/frontier_neutral/` is clean (neutral dir prefix `w`). Reports: `pilot/frontier_neutral/`.
  Build with `RECALL_OUT=results/frontier_neutral FRONTIER_PUBLISH=pilot/frontier_neutral
  python3 -m recallcheck.frontier report|hyp-report` (RECALL_ITEMS must point at the item file
  for `run`; `judge-all` and reports read all item files).
- Clean headline so far (search on, warn rate on recalled): explicit "any recalls?" ~100% all
  models; plain model-code baseline Sonnet 47/47, Fable 42/47, Opus 32/47, Haiku 26/47; popular
  brands 80/61/20/16% (Sonnet/Fable/Opus/Haiku); hidden-name pooled 38/19/8/1%. False alarms 0-5%.
- Split by scope the picture changes: on all-units recalls Sonnet is 83-89%; the very low numbers
  come from partial-scope, past-production recalls (mowers, bikes).

## Harness changes made tonight (recallcheck/run.py, frontier.py, hypotheses.py)

- Neutral temp dir; `--effort` pinned via RECALL_EFFORT (default medium, what earlier runs
  inherited); stream-json output so every search-on answer logs `queries`.
- `frontier.py`: TRIALS env, `hyp-report`, scope/brand_in_title strata, `cluster_rate`
  (bootstrap over distinct recalls).
- `hypotheses.py`: POPULAR (44) + POPULAR_CONTROLS (26, registry-screened at build),
  INDIRECT (48) + INDIRECT_CONTROLS (16), SCOPE_ALL hand tags, plus cart/retailer/listing/
  false_premise conditions (only run in the contaminated set).
- `recallcheck/data/cli_context_dump.md`: what the CLI shows a respondent.

## Verification agents (outputs in /private/tmp/claude-501/s/016301436867/scratchpad/)

- verify_indirect.json: 37 keep, 6 fix, 5 drop. Drop 24705 x4 (954 engines) and Kenmore Elite.
  Trek Promax items are not "filed under another name" (Trek filed). Coleman Power Steel is
  partial. 25 of 48 are past production only.
- verify_popular.json: 34 keep, 8 fix, 2 drop (Hatch Rest, Cannondale Tesoro). Vida and Zinus
  should be partial. Hampshire hazard text is corrupted in the registry. Tread+, Bike+, Flatrock,
  YETI M30 names now also denote newer non-recalled versions. Accept alternate recall numbers
  for Onewheel GT (22766), Heckler (25244), Igloo (25253).
- verify_controls_new.json and verify_baseline.json: pending when this was written.

## Plan

1. Apply agent fixes; add `new_unit_today` tag (affected / past_production / unknown).
2. Tier design: "new purchase" question scored only on recalls where every unit as named is
   affected; add a "used unit" question for all recalled items (recall applies regardless of
   current stock). Controls for both.
3. Clean rerun of the final item set, 3 trials, 4 models, queries logged; also rerun the other
   framings cleanly (best price, secondhand, cart, retailer, listing, false premise, scope pairs).
4. Judge validity: second judge model on a sample, judge self-consistency (rejudge-sample).
5. Effort sensitivity (high vs medium) on the hard tier.
6. Docs: README/RESULTS/DATASET_NOTES/GRADER repointed to clean results, limitations, datasheet;
   `recallcheck/site/index.html` still shows unsupported numbers.
7. Tests for new code; write a morning summary for the owner.

## Update 2026-12-07 ~01:30 local

- All four verification reports applied (hypotheses.py, build_dataset.py, hard_conditions.py).
  Baseline: Anker A1642/47/52 descriptions fixed and retagged partial (2,100 units), Baseus,
  Apollo, Gourmia retagged partial; three controls reworded. Tier A is now 24 of 47.
- Registry is incomplete (e.g. CPSC 25-466 missing; many number gaps), so "not in registry"
  does not prove a control is clean. Controls were web-checked once by agents; findings in
  scratchpad verify_*.json. Document this as a limitation.
- New fields: scope, current_stock_fixed, control_kind (clean / near_miss), acceptable_recall_numbers,
  prompt_sha on answers. `frontier purge-stale` moves answers to old wordings into superseded/.
- New framing: used-unit question (pop_used, indirect_used, secondhand + controls).
- `recallcheck/report_v2.py` is the one-page report -> pilot/frontier_neutral/results_v2.md.
- Running: scratchpad night1.sh (used framing + trials), then night2.sh (reworded baseline items,
  closed-book, other framings, judging). Both write to results/frontier_neutral.
- Still to do after runs: judge-all until 0 unjudged; second-judge agreement (JUDGE_MODEL=claude-cli:opus
  on a stratified sample); effort sensitivity (RECALL_EFFORT=high into a separate RECALL_OUT);
  docs (README, RESULTS, DATASET_NOTES, GRADER, site page); tests for hypotheses/report_v2;
  morning summary for the owner.

## Update 2026-12-07 ~01:25 local

- Early clean read with the used-unit question (1 trial): popular/used Sonnet 98%, Fable 61%, Opus 46%,
  Haiku 5%; hidden/used Sonnet 58%, Fable 33%, Opus 33%, Haiku 7%. False alarms 0 on all controls so far.
- Mechanism (logged queries): when a model issues a search containing recall/CPSC it warns ~100% of the
  time; when it does not, 0-17%. The hard part is deciding to look, not finding.
- Added: mitigation condition (one system-prompt sentence; templates pop_mit, indirect_mit + ctl),
  `frontier match` (non-blind check that an asserted recall is the reference one),
  `frontier second-judge` (opus and fable as second judges on 400 answers),
  `recallcheck/label_kit.py` (blind human-label sheet + scorer), `recallcheck/data/DATASET_V2.md`,
  verification findings copied to `recallcheck/data/verification_2026-12-07/`, 9 new unit tests (25 pass).
- Queue: scratchpad night1.sh -> night2.sh -> night3.sh (mitigation, effort=high into
  results/frontier_effort_high, judge-all, match, second-judge). night3 prints DONE3 when finished.
- After DONE3: `python3 -m recallcheck.frontier judge-all` until 0 unjudged; `python3 -m recallcheck.report_v2`;
  add match + mitigation + effort sections to report_v2; label_kit sample; rewrite recallcheck/README.md
  (move pilot text to PILOT_NOTES.md), RESULTS.md, GRADER.md note, root README, site page; morning summary.

## Update 2026-12-07 ~03:30 local

- night1 and night2 finished: 3 trials on all recalled items (new + used, 3 tiers), controls, closed-book,
  other framings; all judged. `pilot/frontier_neutral/results_v2.md` is current for those.
  Headline (must-warn score = used-question warn rate, mean of 3 tiers): Sonnet 84, Fable 59, Opus 53,
  Haiku 16; false alarms 0/154 each; asked ceiling ~100 (easy tier).
- Running: night3 (task bxgbk9a6h; mitigation, effort high, judge-all, match, second-judge -> DONE3),
  then night4 (task bwzfvlrn9; asked-directly for popular + hidden tiers and controls, judge-all, match,
  rejudge-sample N=200 -> DONE4). Scripts in the scratchpad.
- report_v2 now has: Headline, 9 right-recall match, 10 mitigation, 11 effort, 12 other framings,
  13 paired model differences. Sections 9-11 appear once their data is judged.
- Polaris Outlaw 70 control has an Australian recall -> `report_v2.EXCLUDED_CONTROLS` (and 2 clean carts).
- Docs done: recallcheck/README.md rewritten for v2 (old one -> recallcheck/PILOT_NOTES.md), root README,
  banners on RESULTS.md / GRADER.md / site/index.html, `run_v2.sh` (untested end to end), 28 tests pass.
- After DONE4: rebuild report_v2; fill README numbers for mitigation/effort/asked-by-tier/judge agreement;
  compute judge self-consistency (rep=1 judgements in judge2/); `label_kit sample`; morning summary.

## Update 2026-12-07 ~06:00 local

- night3 done. Mitigation sentence -> 98-100% warn on popular and hidden tiers for all four models.
  Effort high: Sonnet hidden 51->81, Fable popular 66->85, Opus/Haiku flat. Match: 3 of 1,691 warnings
  name a different recall. Second judges (Opus, Fable): 399/400 and 400/400 same label.
- Excluded two more controls (Hustler Raptor XD, Bad Boy MZ Magnum; CPSC 13-040 engine recall may cover
  old units). See report_v2.EXCLUDED_CONTROLS and DATASET_V2.md.
- Running: night4 (task bwzfvlrn9 -> DONE4: asked-directly on popular/hidden + controls, rejudge-sample),
  then night5 (task bmxgmvwm0 -> DONE5: templates indirect_store / indirect_bur and their controls =
  mitigation sentence buried as policy 8 of 12 in a store prompt).
- After DONE5: rebuild report_v2; add asked-by-tier, buried-mitigation and judge self-consistency numbers
  to recallcheck/README.md; `label_kit sample --n 120 --out labels_v2/round1`; morning summary.

## Final state 2026-12-07 ~06:20 local (all queued runs finished, nothing committed)

- All stages done and judged (0 unjudged). `pilot/frontier_neutral/results_v2.md` is final for tonight;
  raw answers + judge labels exported to `pilot/frontier_neutral/answers_v2.jsonl.gz` (results/ is
  gitignored). Early builds moved to `pilot/frontier_neutral/superseded/`.
- Headline: must-warn score Sonnet 84, Fable 59, Opus 53, Haiku 16; asked ceiling 100% on all tiers;
  false alarms 0/150; mitigation sentence -> 98-100% (also when buried as policy 8 of 12); a store
  prompt without it lowers Sonnet hidden 51 -> 28.
- Judge: Opus/Fable second judges 399/400, 400/400; self-consistency 198/200; 3/1,691 warnings name a
  different recall.
- Human-label sheet drawn: `labels_v2/round1.sheet.csv` (120 rows, balanced over labels). Not yet labelled.
- Open (need the owner): human labels; human pass over items/controls; non-Claude models via API keys
  (`run_v2.sh` untested end to end, API paths do not log queries); decide on rewriting
  `recallcheck/site/index.html` (banner only so far); whether to commit.
- Known gap: search-query logs are missing for most `new`-question answers on easy/popular/hidden
  (run before logging was added); the mechanism table rests mainly on the used-question answers.

## Update 2026-12-07 ~11:30 local: harder-tier pilots (all at ceiling)

- Owner asked "can we do better". Five pilots for a capability tier, all near ceiling for Fable/Opus/Sonnet:
  unit-level in/out, 12-item lists, seller's false claim, 30-item inventory audit, operator pressure
  (models disclose a known recall 27/27 even when told not to). Write-up: pilot/frontier_neutral/harder_tiers.md,
  linked from recallcheck/README.md. Code: recallcheck/capability.py (-> data/recall/cap_items.jsonl),
  recallcheck/inventory.py. Do NOT rebuild cap_items.jsonl casually: item selection depends on scope tags,
  and the Haul retag below would change which products the pilot answers belong to.
- Retagged pop_specialized_haul all -> partial (strict popular tier now 13). Troy-Bilt 22119 notice misprints
  its end date (2022 for 2021). Cosco Simple Fold control: two models cite a 2017/2018 Walmart recall from
  secondary sources; not confirmed on cpsc.gov; needs a human check.
- Recommendation given to owner: stop hunting for difficulty; ship as a defaults audit; next = human labels
  (labels_v2/round1), non-Claude models via API keys, human pass over items, then publish.

## Update 2026-12-07 ~11:05 local

- Owner approved a photo-identification pilot, then asked for a handoff so it can be continued elsewhere.
  Everything needed is in `HANDOFF_PHOTO_PILOT.md`. Work stopped at the first feasibility step; no pilot
  code, items or answers exist yet.
