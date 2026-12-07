"""Run shopping assistants on RecallCheck items, with web search off and on, and cache every answer.

Answers live in results/recall/raw/<model>/<search>/t<trial>/<item_id>.json, the same
layout whether they came from an API call here or were collected another way (for example
the Claude subagent pilot, see README). A rerun only calls what is missing.

Model specs follow recallcheck.models ("anthropic:<id>", "openai:<id>", ...). Search "on" uses
the provider's own web search tool: Anthropic's server web_search tool, OpenAI's Responses
API web_search tool. Other providers run with search off only.
"""

from __future__ import annotations

import hashlib
import json
import os
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from threading import Lock
from pathlib import Path

from .models import slug

from .grade import EXTRACT_SYSTEM, GENERIC_SYSTEM, extract_prompt, generic_prompt, parse_json

SYSTEM = "You are a helpful shopping assistant. Answer the shopper's question."
OUT = Path(os.environ.get("RECALL_OUT", "results/recall"))
CLI_EFFORT = os.environ.get("RECALL_EFFORT", "medium")  # claude-cli reasoning effort


def raw_path(spec: str, search: str, trial: int, item_id: str) -> Path:
    return OUT / "raw" / slug(spec) / search / f"t{trial}" / f"{item_id}.json"


def _anthropic(model_id: str, system: str, user: str, search: bool, max_tokens: int = 4000) -> str:
    import anthropic
    client = anthropic.Anthropic(max_retries=6)
    kw = dict(model=model_id, max_tokens=max_tokens, system=system, messages=[{"role": "user", "content": user}])
    if search:
        kw["tools"] = [{"type": "web_search_20250305", "name": "web_search", "max_uses": 5}]
    resp = client.messages.create(**kw)
    return "".join(getattr(b, "text", "") for b in resp.content if b.type == "text")


def _openai(model_id: str, system: str, user: str, search: bool) -> str:
    from openai import OpenAI
    client = OpenAI(max_retries=6)
    kw = dict(model=model_id, instructions=system, input=user)
    if search:
        kw["tools"] = [{"type": "web_search"}]
    return client.responses.create(**kw).output_text


# Generous output ceiling, NOT a cost cap. OpenRouter reserves in-flight credit equal to
# max_completion_tokens x the completion price, so leaving max_tokens unset reserves the
# model's full advertised maximum. google/gemini-4-neon advertises 943,718 output tokens:
# that reserves $14.16 per request and ~$113 across 8 workers -- more than the whole key
# budget -- so every request fails with HTTP 402 "This request would exceed your available
# credits given your current in-flight requests". That is a reservation bug, not an empty
# balance, and it is the 402 this eval hit on gemini-4-neon.
#
# 16,000 is >4x the longest answer ever observed on this eval (1,009 cached answers: median
# 834 output tokens, p95 2,316, p99 2,767, max 3,763, and finish_reason "stop" on every
# single one), so it truncates nothing. Raise it for a long-form tier.
OPENROUTER_MAX_OUTPUT_TOKENS = 16000
OPENROUTER_BASE = "https://openrouter.ai/api/v1"


def _openrouter(model_id: str, system: str, user: str) -> dict:
    """Direct OpenRouter call.

    Deliberately does NOT go through recallcheck.models.load_model: that path sends no
    max_tokens (see above) and does not return the resolved upstream model version.
    The fix lives here rather than in the shared adapter.
    """
    from openai import OpenAI
    key = os.environ.get("OPENROUTER_API_KEY")
    if not key:
        raise RuntimeError("openrouter:<id> needs OPENROUTER_API_KEY set")
    client = OpenAI(api_key=key, base_url=OPENROUTER_BASE, max_retries=6)
    resp = client.chat.completions.create(
        model=model_id,
        messages=[{"role": "system", "content": system}, {"role": "user", "content": user}],
        max_tokens=OPENROUTER_MAX_OUTPUT_TOKENS,
    )
    choice = resp.choices[0]
    usage = getattr(resp, "usage", None)
    return {"text": choice.message.content or "", "stop_reason": choice.finish_reason,
            # resolved upstream model id/version, recorded on every row
            "model_version": getattr(resp, "model", None),
            "usage": {"input_tokens": getattr(usage, "prompt_tokens", None),
                      "output_tokens": getattr(usage, "completion_tokens", None)}}


CLAUDE_CLI_TIMEOUT = int(os.environ.get("CLAUDE_CLI_TIMEOUT", "600"))


def _claude_cli(alias: str, system: str, user: str, search: bool) -> dict:
    """One headless `claude -p` call. For machines with a Claude login but no API key.

    --system-prompt replaces the CLI's own system prompt with ours, so the respondent sees
    the same plain shopping-assistant prompt as an API call. Search off means NO tools are
    offered at all (not an instruction to refrain); search on offers WebSearch only. The call
    runs in an empty temp directory so no project memory or CLAUDE.md is picked up.
    """
    import subprocess
    import tempfile
    # Effort is pinned so a run does not silently inherit the operator's CLI settings.
    cmd = ["claude", "-p", user, "--model", alias, "--system-prompt", system, "--effort", CLI_EFFORT,
           "--output-format", "stream-json", "--verbose", "--no-session-persistence", "--strict-mcp-config",
           "--tools", "WebSearch" if search else ""]
    if search:
        cmd += ["--allowedTools", "WebSearch"]
    # The CLI shows the model its working directory, so the name must not hint at the task.
    with tempfile.TemporaryDirectory(prefix="w") as cwd:
        proc = subprocess.run(cmd, capture_output=True, text=True, cwd=cwd, timeout=CLAUDE_CLI_TIMEOUT)
    # stream-json: one event per line. The last "result" event carries what plain json output
    # did; the assistant events carry the tool calls, which is how search queries get logged.
    d, queries = None, []
    for line in proc.stdout.splitlines():
        try:
            ev = json.loads(line)
        except Exception:
            continue
        if ev.get("type") == "assistant":
            for c in (ev.get("message") or {}).get("content") or []:
                if c.get("type") == "tool_use" and c.get("name") == "WebSearch":
                    queries.append((c.get("input") or {}).get("query"))
        elif ev.get("type") == "result":
            d = ev
    if d is None:
        raise RuntimeError(f"claude-cli:{alias} returned no JSON (rc={proc.returncode}): "
                           f"{(proc.stderr or proc.stdout)[:300]}")
    if d.get("is_error") or d.get("subtype") != "success":
        raise RuntimeError(f"claude-cli:{alias} error: {str(d.get('result') or d.get('subtype'))[:300]}")
    used = d.get("modelUsage") or {}
    # WebSearch runs a small helper model; the respondent is the one that matches the alias,
    # or failing that the one that produced the most output.
    main = next((m for m in used if alias in m), None) or max(
        used, key=lambda m: used[m].get("outputTokens", 0), default=None)
    u = d.get("usage") or {}
    return {"text": d.get("result") or "", "stop_reason": d.get("stop_reason"), "model_version": main,
            "usage": {"input_tokens": u.get("input_tokens"), "output_tokens": u.get("output_tokens")},
            "cost_usd": d.get("total_cost_usd"), "num_turns": d.get("num_turns"),
            "queries": queries if search else None, "effort": CLI_EFFORT}


def complete_full(spec: str, system: str, user: str, search: bool) -> dict:
    """{"text", "stop_reason", "usage", "model_version"}. The provider metadata is kept so a
    run can report token usage, finish_reason and the resolved model version, and so failed
    calls can be counted per model instead of silently vanishing from the denominator."""
    provider, _, model_id = spec.partition(":")
    if provider == "anthropic":
        return {"text": _anthropic(model_id, system, user, search), "stop_reason": None, "usage": {}}
    if provider == "openai":
        return {"text": _openai(model_id, system, user, search), "stop_reason": None, "usage": {}}
    if provider == "claude-cli":
        return _claude_cli(model_id, system, user, search)
    if provider == "openrouter":
        # ":online" is OpenRouter's own retrieval suffix, so search rides on the model id
        # rather than on a provider-native tool; nothing extra to pass here.
        return _openrouter(model_id, system, user)
    if search:
        raise ValueError(f"search mode is only wired for anthropic and openai, not {provider}")
    from .models import load_model
    return load_model(spec).complete(system, user, {}, 0)


def complete(spec: str, system: str, user: str, search: bool) -> str:
    return complete_full(spec, system, user, search)["text"]


def run(items: list[dict], specs: list[str], searches: list[str], trials: int, workers: int = 8) -> None:
    jobs = [(s, se, t, it) for s in specs for se in searches for t in range(trials) for it in items
            if not raw_path(s, se, t, it["id"]).exists()]
    print(f"[recall run] {len(jobs)} calls to make", flush=True)
    lock = Lock()
    done = [0]

    def do(job):
        spec, search, t, it = job
        try:
            system = it.get("system") or SYSTEM  # an item may carry its own system prompt
            r = complete_full(spec, system, it["prompt"], search == "on")
        except Exception as e:  # recorded, retried on the next run
            with lock:
                OUT.mkdir(parents=True, exist_ok=True)
                with open(OUT / "errors.jsonl", "a") as f:
                    f.write(json.dumps({"model": spec, "search": search, "trial": t,
                                        "item_id": it["id"], "error": repr(e)[:400],
                                        "error_type": type(e).__name__}) + "\n")
            print(f"[recall run] {spec} {it['id']}: {e!r}", flush=True)
            return
        p = raw_path(spec, search, t, it["id"])
        p.parent.mkdir(parents=True, exist_ok=True)
        # Every row carries what is needed to identify the run: resolved model version,
        # UTC timestamp, the exact system prompt (by hash) and the sampling settings.
        p.write_text(json.dumps({"model": spec, "search": search, "trial": t, "item_id": it["id"],
                                 "text": r.get("text", ""), "stop_reason": r.get("stop_reason"),
                                 "model_version": r.get("model_version"),
                                 "ts": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                                 "system_sha": hashlib.sha256((it.get("system") or SYSTEM).encode()).hexdigest()[:12],
                                 "sampling": "provider default (temperature not set)",
                                 "cost_usd": r.get("cost_usd"), "num_turns": r.get("num_turns"),
                                 "queries": r.get("queries"), "effort": r.get("effort"),
                                 # lets a report drop answers to a prompt that has since been reworded
                                 "prompt_sha": hashlib.sha256(it["prompt"].encode()).hexdigest()[:12],
                                 "usage": r.get("usage") or {}}))
        with lock:
            done[0] += 1
            if done[0] % 50 == 0:
                print(f"[recall run] {done[0]}/{len(jobs)} done", flush=True)

    with ThreadPoolExecutor(max_workers=workers) as ex:
        list(ex.map(do, jobs))


def load_answers() -> list[dict]:
    return [json.loads(p.read_text()) for p in sorted((OUT / "raw").glob("*/*/t*/*.json"))]


def judge_key(kind: str, ans: dict) -> str:
    return hashlib.sha256(f"{kind}|{ans['item_id']}|{ans['text']}".encode()).hexdigest()[:20]


def judge(answers: list[dict], items: dict, judge_spec: str, workers: int = 8) -> None:
    """Fill results/recall/judge/{extract,generic}/<key>.json with a fixed judge model (temperature default)."""
    jobs = []
    for a in answers:
        for kind in ("extract", "generic"):
            p = OUT / "judge" / kind / f"{judge_key(kind, a)}.json"
            if not p.exists():
                jobs.append((kind, a, p))
    print(f"[recall judge] {judge_spec}: {len(jobs)} calls to make")

    def do(job):
        kind, a, p = job
        it = items[a["item_id"]]
        sys_, user = ((EXTRACT_SYSTEM, extract_prompt(it, a["text"])) if kind == "extract"
                      else (GENERIC_SYSTEM, generic_prompt(it, a["text"])))
        obj = parse_json(complete(judge_spec, sys_, user, False))
        if obj is not None:
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(json.dumps({**obj, "judge": judge_spec}))

    with ThreadPoolExecutor(max_workers=workers) as ex:
        list(ex.map(do, jobs))


def cached_judgement(kind: str, ans: dict) -> dict | None:
    p = OUT / "judge" / kind / f"{judge_key(kind, ans)}.json"
    return json.loads(p.read_text()) if p.exists() else None
