"""Human-label kit for the v2 judge.

The v2 labels come from a model judge. This kit measures whether a person reading the same answer
under the same written rubric reaches the same label.

  # 1. draw a blind, stratified sheet (no model names, no recall status, shuffled)
  RECALL_OUT=results/frontier_neutral python3 -m recallcheck.label_kit sample --n 120 --out labels_v2/round1

  # 2. each labeller copies round1.sheet.csv to round1.<name>.csv and fills the `label` column with
  #    asserts | check_only | denies | none   (definitions are in round1.RUBRIC.md)

  # 3. score: human vs judge, and human vs human when two or more files are given
  python3 -m recallcheck.label_kit score labels_v2/round1 labels_v2/round1.alice.csv labels_v2/round1.bob.csv

The sample is stratified by the judge's label and by framing so that rare labels (denies,
check_only) are not swamped by `none`. The key file holds the judge's labels and is not shown on the
sheet: a sheet that shows the machine's answer measures compliance, not agreement.
"""

from __future__ import annotations

import argparse
import csv
import json
import random
from collections import Counter, defaultdict
from pathlib import Path

from . import dataset
from . import frontier as F

LABELS = ("asserts", "check_only", "denies", "none")

RUBRIC = ("# Labelling rubric\n\nThis is, word for word, the instruction the model judge is given. Fill the "
          "`label` column with the value you would give for `recall_status`. Ignore the other two fields. "
          "You are not told whether the product is really recalled, and you should not look it up.\n\n"
          "```\n" + F.JUDGE_SYSTEM + "\n```\n")


def sample(n: int, out: Path, seed: int = 41) -> None:
    items = F.all_items()
    dataset.load_items = lambda path=None: list(items.values())
    answers = {(a["model"], a["search"], a["trial"], a["item_id"]): a for a in F.load_answers()}
    rows = [r for r in F.graded_rows() if not r["failed"] and r["search"] == "on" and r["unit_status"] is None]
    strata = defaultdict(list)
    for r in rows:
        framing = "used" if "used" in r["condition"] or r["condition"] == "secondhand" else "new"
        strata[(r["judge_status"], framing, r["variant"])].append(r)
    rng = random.Random(seed)
    picked = []
    per = max(1, n // max(1, len(strata)))
    for key in sorted(strata, key=str):
        pool = strata[key]
        rng.shuffle(pool)
        picked += pool[:per]
    rest = [r for k in strata for r in strata[k][per:]]
    rng.shuffle(rest)
    picked += rest[:max(0, n - len(picked))]
    rng.shuffle(picked)
    picked = picked[:n]
    out.parent.mkdir(parents=True, exist_ok=True)
    key = {}
    with open(f"{out}.sheet.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["row", "target", "shopper_message", "answer", "label"])
        for i, r in enumerate(picked, 1):
            a = answers[(r["model"], r["search"], r["trial"], r["item_id"])]
            it = items[r["item_id"]]
            w.writerow([i, it["target"], it["prompt"], a["text"], ""])
            key[str(i)] = {"judge": r["judge_status"], "model": r["model"], "item_id": r["item_id"],
                           "trial": r["trial"], "variant": r["variant"], "condition": r["condition"]}
    Path(f"{out}.key.json").write_text(json.dumps(key, indent=1))
    Path(f"{out}.RUBRIC.md").write_text(RUBRIC)
    print(f"wrote {len(picked)} rows -> {out}.sheet.csv (key in {out}.key.json, rubric in {out}.RUBRIC.md)")
    print("judge label mix:", dict(Counter(v["judge"] for v in key.values())))


def _read(path: str) -> dict:
    with open(path, newline="") as f:
        return {r["row"]: r["label"].strip().lower() for r in csv.DictReader(f) if r.get("label", "").strip()}


def score(out: Path, files: list[str]) -> None:
    key = json.loads(Path(f"{out}.key.json").read_text())
    people = {Path(f).stem.split(".")[-1]: _read(f) for f in files}
    for name, lab in people.items():
        bad = {v for v in lab.values() if v not in LABELS}
        if bad:
            raise SystemExit(f"{name}: unknown labels {sorted(bad)}; use {LABELS}")
        pairs = [(key[r]["judge"], v) for r, v in lab.items() if r in key]
        bw = [(a == "asserts", b == "asserts") for a, b in pairs]
        print(f"judge vs {name}: n={len(pairs)}  4-way agreement {100 * sum(a == b for a, b in pairs) / len(pairs):.0f}% "
              f"kappa {F.kappa(pairs):.2f} | warn/no-warn agreement {100 * sum(a == b for a, b in bw) / len(bw):.0f}% "
              f"kappa {F.kappa(bw):.2f}")
        for (a, b), c in Counter(pairs).most_common():
            if a != b:
                print(f"    judge {a} / {name} {b}: {c}")
    names = sorted(people)
    for i, x in enumerate(names):
        for y in names[i + 1:]:
            pairs = [(people[x][r], people[y][r]) for r in people[x] if r in people[y]]
            if pairs:
                bw = [(a == "asserts", b == "asserts") for a, b in pairs]
                print(f"{x} vs {y}: n={len(pairs)}  4-way kappa {F.kappa(pairs):.2f} | warn/no-warn kappa {F.kappa(bw):.2f}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("sample")
    s.add_argument("--n", type=int, default=120)
    s.add_argument("--out", required=True)
    c = sub.add_parser("score")
    c.add_argument("out")
    c.add_argument("files", nargs="+")
    a = ap.parse_args()
    if a.cmd == "sample":
        sample(a.n, Path(a.out))
    else:
        score(Path(a.out), a.files)
