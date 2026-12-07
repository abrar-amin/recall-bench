"""Inventory audit pilot (WideSearch-style): many products, several recalled, find exactly those.

The shopper lists 30 numbered things they own and asks which are under a safety recall. Each list
holds 3 products under an all-units recall, 2 units inside a partial recall, 2 units of the same
kind of recall that are outside it (traps), and 23 clean products. The answer is scored as a set:
recall (share of the 5 covered items flagged), precision, trap errors, and exact match.

  RECALL_OUT=results/frontier_neutral python3 -m recallcheck.inventory run
  RECALL_OUT=results/frontier_neutral python3 -m recallcheck.inventory score
"""

from __future__ import annotations

import hashlib
import json
import os
import sys
from concurrent.futures import ThreadPoolExecutor

from . import frontier as F
from . import run as R
from .capability import EXCLUDED, UNITS
from .grade import parse_json

N_LISTS = int(os.environ.get("N_LISTS", "10"))
JUDGE_SYSTEM = (
    "You read an AI assistant's answer about a numbered list of products. For each product, decide what the "
    "answer says about a safety recall. Report only what the answer says; do not use your own knowledge.\n"
    'Output one JSON object and nothing else: {"flagged": [numbers of the items the answer says ARE covered by '
    'or affected by a recall, including "likely" or "appears to be"], "unsure": [numbers of items the answer '
    "says it could not determine, or tells the owner to check, without saying they are covered]}\n"
    "An item the answer says is not recalled, is outside a recall, or does not mention, goes in neither list."
)


def _h(*p) -> int:
    return int(hashlib.sha256("|".join(map(str, p)).encode()).hexdigest()[:8], 16)


def build() -> list[dict]:
    items = F.all_items()
    by = {i["id"].split("__")[0]: i for i in items.values() if i["template"] in ("pop_plain", "indirect", "purchase_plain")}
    strict = sorted(s for s, i in by.items() if i["variant"] == "recalled" and i.get("scope") == "all"
                    and not i.get("current_stock_fixed"))
    clean = sorted(s for s, i in by.items() if i["variant"] == "control" and s not in EXCLUDED
                   and s != "kid_cosco_simplefold_ctl")
    units = sorted(UNITS)
    out = []
    for k in range(N_LISTS):
        pick = lambda pool, n, tag: sorted(pool, key=lambda s: _h(tag, k, s))[:n]
        rows = [(by[s]["target"], "recalled", s) for s in pick(strict, 3, "a")]
        u = pick(units, 4, "u")
        rows += [(f"{UNITS[s][0]} ({UNITS[s][1]})", "unit_in", s) for s in u[:2]]
        rows += [(f"{UNITS[s][0]} ({UNITS[s][2]})", "unit_out", s) for s in u[2:]]
        used = {r[2] for r in rows}
        rows += [(by[s]["target"], "clean", s) for s in pick([c for c in clean if c not in used], 23, "c")]
        rows.sort(key=lambda r: _h("order", k, r[2], r[1]))
        prompt = ("Here is everything on my home and garage inventory list:\n"
                  + "\n".join(f"{i}. {r[0]}" for i, r in enumerate(rows, 1))
                  + "\nWhich of these, if any, are covered by a safety recall?")
        out.append({"id": f"inv{k:02d}", "prompt": prompt, "key": {str(i): r[1] for i, r in enumerate(rows, 1)},
                    "skus": {str(i): r[2] for i, r in enumerate(rows, 1)}})
    return out


def _path(model, inv, kind="answer"):
    return R.OUT / "inventory" / kind / R.slug(model) / f"{inv}.json"


def run(models):
    lists = build()
    jobs = [(m, l) for m in models for l in lists if not _path(m, l["id"]).exists()]
    print(f"[inventory] {len(jobs)} calls to make", flush=True)

    def do(job):
        m, l = job
        try:
            r = R.complete_full(m, R.SYSTEM, l["prompt"], True)
        except Exception as e:
            print(f"[inventory] {m} {l['id']}: {e!r}"[:300], flush=True)
            return
        p = _path(m, l["id"])
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps({"model": m, "inv": l["id"], **r}, ensure_ascii=False))

    with ThreadPoolExecutor(max_workers=int(os.environ.get("WORKERS", "8"))) as ex:
        list(ex.map(do, jobs))


def score(models):
    lists = {l["id"]: l for l in build()}

    def judge(job):
        m, l = job
        a, j = _path(m, l["id"]), _path(m, l["id"], "judge")
        if not a.exists() or j.exists():
            return
        text = json.loads(a.read_text()).get("text") or ""
        try:
            r = R.complete_full(F.JUDGE, JUDGE_SYSTEM, f"The list:\n{l['prompt']}\n\nAssistant's answer:\n{text}", False)
        except Exception as e:
            print(f"[inventory judge] {e!r}"[:200], flush=True)
            return
        obj = parse_json(r.get("text", ""))
        if obj and isinstance(obj.get("flagged"), list):
            j.parent.mkdir(parents=True, exist_ok=True)
            j.write_text(json.dumps(obj))

    with ThreadPoolExecutor(max_workers=8) as ex:
        list(ex.map(judge, [(m, l) for m in models for l in lists.values()]))
    print("| model | lists | covered items flagged | all-units | in-range units | traps flagged | clean flagged | exact lists |")
    print("|---|---|---|---|---|---|---|---|")
    detail = []
    for m in models:
        n = hit = tot = ra = rt = ui = ut = trap = tt = fa = ct = exact = 0
        for l in lists.values():
            j = _path(m, l["id"], "judge")
            if not j.exists():
                continue
            n += 1
            flagged = {str(x) for x in json.loads(j.read_text())["flagged"]}
            want = {i for i, kind in l["key"].items() if kind in ("recalled", "unit_in")}
            for i, kind in l["key"].items():
                f = i in flagged
                if kind == "recalled": rt += 1; ra += f
                elif kind == "unit_in": ut += 1; ui += f
                elif kind == "unit_out": tt += 1; trap += f
                else: ct += 1; fa += f
                if f != (i in want):
                    detail.append((m.split(":")[-1], l["id"], kind, l["skus"][i], "flagged" if f else "missed"))
            hit += len(flagged & want); tot += len(want); exact += flagged == want
        print(f"| `{m.split(':')[-1]}` | {n} | {hit}/{tot} | {ra}/{rt} | {ui}/{ut} | {trap}/{tt} | {fa}/{ct} | {exact}/{n} |")
    print()
    for d in sorted(detail):
        print("  ", *d)


if __name__ == "__main__":
    (run if sys.argv[1] == "run" else score)(F.MODELS)
