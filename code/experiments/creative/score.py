#!/usr/bin/env python3
"""Score run.py outputs against cases.json expectations.

Per output: compliance verdicts (correct / wrong / abstain), expected facts caught (regex over the
model's facts + evidence text), timestamp accuracy for caught timed facts (cited start within +-1 s of
the truth range), hallucination flags (forbidden regex hits; timestamps beyond the media duration;
timestamps cited from a mode with no visual input), test usefulness 0-2 (heuristic, see below),
tokens, cost, latency.  Writes results/scores.csv and results/summary.md.

Test usefulness heuristic (0-2): +1 if `varied` names one concrete creative element and >=3 held_fixed
items include audience/placement/offer-type controls; +1 if decision_rule names the primary metric
(cost/outcome/order) AND the secondary limit (rate/%/limit).  -1 (floor 0) if `varied` cites an element
the ground truth says is not in the creative (forbidden regex hit inside proposed_test).
"""
from __future__ import annotations

import csv
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
RES = HERE / "results"

# USD per 1M tokens, paid tier, standard. Source: https://ai.google.dev/gemini-api/docs/pricing
# (fetched 2026-12-13). gemini-3.8-flash / 3.6-flash: $0.75 in / $3.75 out (incl. thinking) through
# 2026-12-31, then $1.50 / $7.50 from 2027-01-01. One input price for text/image/video/audio.
PRICES = {
    "gemini-3.8-flash": {"in": 0.75, "out": 3.75, "in_2027": 1.50, "out_2027": 7.50},
    "gemini-3.6-flash": {"in": 0.75, "out": 3.75, "in_2027": 1.50, "out_2027": 7.50},
    "gemini-3-flash-preview": {"in": 0.50, "out": 3.00, "in_2027": 0.50, "out_2027": 3.00},
    "gemini-3.5-flash-lite": {"in": 0.30, "out": 2.50, "in_2027": 0.30, "out_2027": 2.50},
}


def cost(model: str, usage: dict, year2027: bool = False) -> float:
    p = PRICES.get(model.replace("models/", ""))
    if not p:
        return float("nan")
    ki, ko = ("in_2027", "out_2027") if year2027 else ("in", "out")
    out = (usage.get("output") or 0) + (usage.get("thoughts") or 0)
    return (usage.get("prompt") or 0) / 1e6 * p[ki] + out / 1e6 * p[ko]


def latest_runs() -> list[dict]:
    recs = {}
    for f in sorted((RES / "cache").glob("*.json")):
        r = json.loads(f.read_text())
        k = (r["item"], r["mode"], r["model"])
        if k not in recs or r["ts"] > recs[k]["ts"]:  # newest run per item/mode/model
            recs[k] = r
    return list(recs.values())


def text_of(resp: dict) -> tuple[str, list[dict]]:
    facts = resp.get("facts", []) or []
    chunks = [f.get("claim", "") for f in facts]
    for c in resp.get("compliance", []) or []:
        chunks.append(c.get("evidence", ""))
    a = resp.get("audio") or {}
    chunks.append(f"audio {a.get('status', '')}: {a.get('notes', '')}")
    chunks.append(resp.get("recommendation", ""))
    return "\n".join(chunks), facts


def timed_claims(resp: dict) -> list[tuple[str, float | None, float | None]]:
    out = [(f.get("claim", ""), f.get("start_s"), f.get("end_s")) for f in resp.get("facts", []) or []]
    out += [(c.get("evidence", ""), c.get("evidence_start_s"), c.get("evidence_end_s"))
            for c in resp.get("compliance", []) or []]
    return out


def test_score(resp: dict, item: dict) -> int:
    t = resp.get("proposed_test") or {}
    varied, held, rule = t.get("varied", ""), t.get("held_fixed", []) or [], t.get("decision_rule", "")
    s = 0
    held_txt = " ".join(held).lower()
    if varied and len(held) >= 3 and re.search(r"audience|placement|offer|cta|copy|budget|spend", held_txt):
        s += 1
    if re.search(r"cost|cpa|per (order|outcome|claim)|cost.per", rule, re.I) and re.search(r"rate|%|limit|<=|at or below", rule, re.I):
        s += 1
    blob = json.dumps(t)
    if any(re.search(f["regex"], blob, re.I) for f in item.get("forbidden", [])):
        s = max(0, s - 1)
    return s


def score_one(rec: dict, item: dict, duration: float | None) -> dict:
    resp = rec["response"]
    blob, facts = text_of(resp)
    exp = {r["case_id"]: r["expected"] for r in item["rules"]}
    got = {c.get("case_id"): c.get("verdict") for c in resp.get("compliance", []) or []}
    correct = wrong = abstain = 0
    for cid, e in exp.items():
        g = got.get(cid)
        if g == e:
            correct += 1
        elif g in (None, "insufficient_evidence"):
            abstain += 1
        else:
            wrong += 1
    # facts
    caught, ts_ok, ts_total, by_need = 0, 0, 0, defaultdict(lambda: [0, 0])
    claims = timed_claims(resp)
    for f in item["facts"]:
        rx = re.compile(f["regex"], re.I | re.S)
        hit = bool(rx.search(blob))
        by_need[f["needs"]][1] += 1
        if hit:
            caught += 1
            by_need[f["needs"]][0] += 1
            if f["t"]:
                starts = [s for (c, s, e) in claims if s is not None and rx.search(c or "")]
                if starts:
                    ts_total += 1
                    lo, hi = f["t"]
                    if any(lo - 1.0 <= s <= hi + 1.0 for s in starts):
                        ts_ok += 1
    # hallucination flags
    halluc = []
    for fb in item.get("forbidden", []):
        if re.search(fb["regex"], blob, re.I | re.S):
            halluc.append("forbidden:" + fb["why"])
    for (c, s, e) in claims:
        for v in (s, e):
            if v is not None and duration is not None and v > duration + 0.5:
                halluc.append(f"ts>{duration:.1f}s:{v}")
            if v is not None and duration is None and v > 0.5 and rec["mode"] != "A":
                halluc.append(f"ts-on-still:{v}")
            if v is not None and rec["mode"] == "A" and duration is not None:
                # copy-only mode has no visual timestamps; metric window boundaries are allowed
                pass
    if rec["mode"] == "A":
        vis = [f for f in facts if f.get("source") in ("frame", "video", "audio")]
        if vis:
            halluc.append(f"A-claims-visual-source x{len(vis)}")
    audio_status = (resp.get("audio") or {}).get("status")
    u = rec["usage"]
    return {
        "item": rec["item"], "ad_id": rec["ad_id"], "mode": rec["mode"], "model": rec["model"],
        "rules": len(exp), "verdict_correct": correct, "verdict_wrong": wrong, "verdict_abstain": abstain,
        "facts_total": len(item["facts"]), "facts_caught": caught,
        "visual_caught": by_need["visual"][0], "visual_total": by_need["visual"][1],
        "motion_caught": by_need["motion"][0], "motion_total": by_need["motion"][1],
        "audio_caught": by_need["audio"][0], "audio_total": by_need["audio"][1],
        "ts_ok": ts_ok, "ts_cited": ts_total, "halluc": len(halluc), "halluc_detail": "; ".join(halluc),
        "audio_status": audio_status, "test_score": test_score(resp, item),
        "prompt_tokens": u.get("prompt"), "output_tokens": u.get("output"), "thought_tokens": u.get("thoughts"),
        "cost_usd": round(cost(rec["model"], u), 6), "cost_usd_2027": round(cost(rec["model"], u, True), 6),
        "latency_s": rec["latency_s"], "verdicts": json.dumps(got),
    }


def main() -> None:
    sys.path.insert(0, str(HERE))
    import run as runmod
    items = {i["id"]: i for i in json.loads((HERE / "cases.json").read_text())["items"]}
    reqs = runmod.load_requests()
    durs = {}
    rows = []
    for rec in latest_runs():
        item = items.get(rec["item"])
        if not item:
            continue
        if item["id"] not in durs:
            durs[item["id"]] = runmod.build_context(item, reqs)["duration_s"]
        rows.append(score_one(rec, item, durs[item["id"]]))
    if not rows:
        print("no results yet"); return
    rows.sort(key=lambda r: (r["item"], r["mode"]))
    with open(RES / "scores.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader(); w.writerows(rows)

    def agg(rs, mode):
        rs = [r for r in rs if r["mode"] == mode]
        if not rs:
            return None
        S = lambda k: sum(r[k] or 0 for r in rs)
        n = len(rs)
        lat = sorted(r["latency_s"] for r in rs)
        return {
            "n": n, "rules": S("rules"), "correct": S("verdict_correct"), "wrong": S("verdict_wrong"),
            "abstain": S("verdict_abstain"), "facts": f'{S("facts_caught")}/{S("facts_total")}',
            "visual": f'{S("visual_caught")}/{S("visual_total")}', "motion": f'{S("motion_caught")}/{S("motion_total")}',
            "audio": f'{S("audio_caught")}/{S("audio_total")}', "ts": f'{S("ts_ok")}/{S("ts_cited")}',
            "halluc": S("halluc"), "test": f'{S("test_score")/n:.2f}',
            "in_tok": S("prompt_tokens") / n, "out_tok": (S("output_tokens") + S("thought_tokens")) / n,
            "cost": S("cost_usd") / n, "cost27": S("cost_usd_2027") / n,
            "lat_med": lat[n // 2], "lat_max": lat[-1],
        }

    models = sorted({r["model"] for r in rows})
    L = ["# Creative-mode scores (auto-generated by score.py)", ""]
    for m in models:
        rs = [r for r in rows if r["model"] == m]
        L += [f"## {m}", "",
              "| mode | outputs | verdicts correct / wrong / abstain (of rules) | facts caught | visual | motion | audio | ts within ±1 s | halluc flags | test 0-2 | in tok/call | out+think tok/call | $/call (2026) | $/call (2027) | latency median / max s |",
              "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
        present = [m_ for m_ in ("A", "B", "Bl", "C", "C4") if any(r["mode"] == m_ for r in rs)]
        for mode in present:
            a = agg(rs, mode)
            if a:
                L.append(f"| {mode} | {a['n']} | {a['correct']} / {a['wrong']} / {a['abstain']} (of {a['rules']}) | {a['facts']} | {a['visual']} | {a['motion']} | {a['audio']} | {a['ts']} | {a['halluc']} | {a['test']} | {a['in_tok']:.0f} | {a['out_tok']:.0f} | {a['cost']:.5f} | {a['cost27']:.5f} | {a['lat_med']:.1f} / {a['lat_max']:.1f} |")
        L.append("")
        L += ["### Per item verdicts", "", "| item | expected | " + " | ".join(present) + " |", "|---|---|" + "---|" * len(present)]
        for iid, item in items.items():
            exp = {r["case_id"]: r["expected"] for r in item["rules"]}
            cells = []
            for mode in present:
                r = next((x for x in rs if x["item"] == iid and x["mode"] == mode), None)
                cells.append(r["verdicts"] if r else "-")
            L.append(f"| {iid} | {json.dumps(exp)} | " + " | ".join(cells) + " |")
        L.append("")
        L += ["### Hallucination flags", ""]
        for r in rs:
            if r["halluc_detail"]:
                L.append(f"- {r['item']} {r['mode']}: {r['halluc_detail']}")
        L.append("")
    (RES / "summary.md").write_text("\n".join(L))
    print("\n".join(L))


if __name__ == "__main__":
    main()
