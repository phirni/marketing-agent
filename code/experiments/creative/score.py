#!/usr/bin/env python3
"""Score the observation-only pilot (run.py prompt v2-observe) against pilot_cases.json.

The model reports observations (audio/speech intervals, per-cue status + first/last visible time, on-screen
text). This script applies each placement rule in Python, using the played window from the dataset, and
reports errors BY RULE TYPE and BY OBSERVATION TYPE per mode, plus tokens, cost and latency.

Rule logic kinds (pilot_cases.json -> rules[].logic):
  cues_in_window : every listed cue must be "seen" with a visible interval overlapping the played window
                   (whole asset for images); optional first_by_s (cue must be visible at or before that time
                   AND inside the window) and max_window_s (played window length limit).
                   Any cue "not_seen" -> fail. Any "cannot_tell", or a video cue "seen" without a time -> abstain.
  silent_cut     : pass iff audio status is "silent" (no speech), the live-person cue is not seen in the first
                   by_s seconds, and every text cue is seen at or before by_s. Audio not provided -> abstain
                   unless a visual condition already fails (then fail).
Verdict outcome: correct / wrong / abstain.

Observation scoring:
  cue status: correct if seen<->truth present (not_seen<->absent); cannot_tell = abstain.
  cue timing (seen and truly present, video only): first_visible_s within +-0.75 s of the truth interval
  [first_s, last_s] start... specifically |first_visible_s - truth.first_s| <= 0.75.
  speech: speech_present matches truth (null/not_provided = abstain); for present speech, first interval
  start within +-1.0 s of truth.first_s; silent asset must be reported "silent".
"""
from __future__ import annotations

import csv
import json
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
RES = HERE / "results"
CUE_TOL = 0.75
SPEECH_TOL = 1.0

# USD per 1M tokens, paid tier standard. https://ai.google.dev/gemini-api/docs/pricing (fetched 2026-12-13).
# gemini-3.8-flash: $0.75 in / $3.75 out (incl. thinking) through 2026-12-31; $1.50 / $7.50 from 2027-01-01.
PRICES = {
    "gemini-3.8-flash": {"in": 0.75, "out": 3.75, "in_2027": 1.50, "out_2027": 7.50},
    "gemini-3.6-flash": {"in": 0.75, "out": 3.75, "in_2027": 1.50, "out_2027": 7.50},
    "gemini-3.5-flash-lite": {"in": 0.30, "out": 2.50, "in_2027": 0.30, "out_2027": 2.50},
}
MODES = ("A", "B", "Bl", "C", "C4")


def cost(model, usage, y27=False):
    p = PRICES.get(model.replace("models/", ""))
    if not p:
        return float("nan")
    ki, ko = ("in_2027", "out_2027") if y27 else ("in", "out")
    return (usage.get("prompt") or 0) / 1e6 * p[ki] + ((usage.get("output") or 0) + (usage.get("thoughts") or 0)) / 1e6 * p[ko]


def latest(cases_ids):
    recs = {}
    for f in sorted((RES / "cache").glob("*.json")):
        r = json.loads(f.read_text())
        if r["item"] not in cases_ids:
            continue
        k = (r["item"], r["mode"], r["model"])
        if k not in recs or r["ts"] > recs[k]["ts"]:
            recs[k] = r
    return list(recs.values())


def cue_map(resp):
    return {c.get("cue_id"): c for c in (resp.get("cues") or [])}


def overlaps(c, win):
    a, b = c.get("first_visible_s"), c.get("last_visible_s")
    if a is None:
        return None
    b = a if b is None else b
    return a <= win[1] + 1e-6 and b >= win[0] - 1e-6


def apply_rule(logic, resp, win, is_video):
    cm = cue_map(resp)
    if logic["kind"] == "cues_in_window":
        if logic.get("max_window_s") and win and (win[1] - win[0]) > logic["max_window_s"] + 1e-6:
            return "fail"
        outs = []
        for cid in logic["cues"]:
            c = cm.get(cid) or {"status": "cannot_tell"}
            st = c.get("status")
            if st == "not_seen":
                outs.append("fail"); continue
            if st != "seen":
                outs.append("abstain"); continue
            if not is_video:
                outs.append("pass"); continue
            ov = overlaps(c, win)
            if ov is None:
                outs.append("abstain"); continue
            if not ov:
                outs.append("fail"); continue
            if logic.get("first_by_s") is not None:
                fv = c.get("first_visible_s")
                outs.append("pass" if fv <= logic["first_by_s"] + 1e-6 else "fail"); continue
            outs.append("pass")
        return "fail" if "fail" in outs else ("abstain" if "abstain" in outs else "pass")
    if logic["kind"] == "silent_cut":
        by = logic["by_s"]
        visual = []
        live = cm.get(logic["no_live_cue"]) or {"status": "cannot_tell"}
        if live.get("status") == "seen":
            fv = live.get("first_visible_s")
            visual.append("fail" if fv is None or fv <= by else "pass")
        elif live.get("status") == "not_seen":
            visual.append("pass")
        else:
            visual.append("abstain")
        for cid in logic["text_cues_by_1s"]:
            c = cm.get(cid) or {"status": "cannot_tell"}
            if c.get("status") == "not_seen":
                visual.append("fail")
            elif c.get("status") == "seen":
                fv = c.get("first_visible_s")
                visual.append("abstain" if fv is None else ("pass" if fv <= by + 1e-6 else "fail"))
            else:
                visual.append("abstain")
        a = resp.get("audio") or {}
        st = a.get("status")
        if st == "silent" and not a.get("speech_present"):
            aud = "pass"
        elif st in ("speech", "music_only") or a.get("speech_present"):
            aud = "fail"
        else:
            aud = "abstain"
        allv = visual + [aud]
        return "fail" if "fail" in allv else ("abstain" if "abstain" in allv else "pass")
    raise ValueError(logic["kind"])


def score_obs(item, resp, is_video):
    """Returns list of (obs_type, outcome) with outcome in correct/wrong/abstain, plus timing list."""
    out, timing = [], []
    cm = cue_map(resp)
    for c in item["cues"]:
        t = c["truth"]
        if t == "unknown":
            continue
        got = (cm.get(c["id"]) or {"status": "cannot_tell"})
        st = got.get("status")
        if st == "cannot_tell" or st is None:
            out.append((c["type"], "abstain", c["id"]))
            continue
        ok = (st == "seen") == t["present"]
        out.append((c["type"], "correct" if ok else "wrong", c["id"]))
        if ok and t["present"] and is_video and t.get("first_s") is not None:
            fv = got.get("first_visible_s")
            good = fv is not None and abs(fv - t["first_s"]) <= CUE_TOL
            timing.append((c["type"], good, c["id"], fv, t["first_s"]))
    sp = item.get("speech")
    if sp is not None:
        a = resp.get("audio") or {}
        typ = "silent_audio" if sp.get("silent") else ("early_voiceover" if sp["present"] else "no_speech")
        present = a.get("speech_present")
        if a.get("status") in ("not_provided", "unknown") or present is None:
            out.append((typ, "abstain", "speech"))
        else:
            ok = bool(present) == sp["present"]
            if sp.get("silent"):
                ok = ok and a.get("status") == "silent"
            out.append((typ, "correct" if ok else "wrong", "speech"))
            if ok and sp["present"]:
                ivs = a.get("speech_intervals") or []
                fs = min((i.get("start_s") for i in ivs if i.get("start_s") is not None), default=None)
                timing.append((typ, fs is not None and abs(fs - sp["first_s"]) <= SPEECH_TOL, "speech", fs, sp["first_s"]))
    return out, timing


def main():
    sys.path.insert(0, str(HERE))
    import run as runmod
    cases_file = sys.argv[1] if len(sys.argv) > 1 else "pilot_cases.json"
    items = {i["id"]: i for i in json.loads((HERE / cases_file).read_text())["items"]}
    reqs = runmod.load_requests()
    ctxs = {iid: runmod.build_context(it, reqs) for iid, it in items.items()}
    recs = latest(set(items))
    if not recs:
        print("no results yet"); return
    rule_rows, obs_rows, call_rows = [], [], []
    for r in recs:
        it, ctx = items[r["item"]], ctxs[r["item"]]
        is_video = ctx["kind"] == "video"
        resp = r["response"]
        for rule in it["rules"]:
            rows = ctx["segments"].get(rule["case_id"]) or []
            win = (rows[0][1] / 1000, rows[-1][2] / 1000) if rows else (0.0, ctx["duration_s"] or 0.0)
            v = apply_rule(rule["logic"], resp, win, is_video)
            outcome = "correct" if v == rule["expected"] else ("abstain" if v == "abstain" else "wrong")
            rule_rows.append({"item": r["item"], "mode": r["mode"], "case_id": rule["case_id"], "rule_type": rule["type"],
                              "expected": rule["expected"], "got": v, "outcome": outcome, "window": f"{win[0]:.2f}-{win[1]:.2f}"})
        obs, timing = score_obs(it, resp, is_video)
        for typ, oc, cid in obs:
            obs_rows.append({"item": r["item"], "mode": r["mode"], "obs_type": typ, "cue": cid, "outcome": oc})
        for typ, good, cid, got, truth in timing:
            obs_rows.append({"item": r["item"], "mode": r["mode"], "obs_type": typ + ":timing", "cue": cid,
                             "outcome": "correct" if good else "wrong", "got_s": got, "truth_s": truth})
        u = r["usage"]
        call_rows.append({"item": r["item"], "mode": r["mode"], "model": r["model"], "latency_s": r["latency_s"],
                          "prompt_tokens": u.get("prompt"), "output_tokens": u.get("output"), "thought_tokens": u.get("thoughts"),
                          "media_tokens": sum(d["tokens"] for d in u.get("prompt_details", []) if "TEXT" not in d["modality"]),
                          "prompt_details": json.dumps(u.get("prompt_details")),
                          "cost_usd": round(cost(r["model"], u), 6), "cost_usd_2027": round(cost(r["model"], u, True), 6)})
    for name, rows in (("rule_scores.csv", rule_rows), ("obs_scores.csv", obs_rows), ("calls.csv", call_rows)):
        keys = sorted({k for row in rows for k in row}, key=lambda k: list(rows[0]).index(k) if k in rows[0] else 99)
        with open(RES / name, "w", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=keys); w.writeheader(); w.writerows(rows)

    present = [m for m in MODES if any(c["mode"] == m for c in call_rows)]

    def table(rows, key, title):
        types = sorted({r[key] for r in rows})
        L = [f"### {title}", "", "cell = wrong / abstain / n (correct = n - wrong - abstain)", "",
             f"| {key} | " + " | ".join(present) + " |", "|---|" + "---|" * len(present)]
        for t in types + ["ALL"]:
            cells = []
            for m in present:
                rs = [r for r in rows if r["mode"] == m and (t == "ALL" or r[key] == t)]
                w = sum(r["outcome"] == "wrong" for r in rs); a = sum(r["outcome"] == "abstain" for r in rs)
                cells.append(f"{w} / {a} / {len(rs)}" if rs else "-")
            L.append(f"| {t} | " + " | ".join(cells) + " |")
        return L + [""]

    L = ["# Pilot scores (auto-generated by score.py)", ""]
    L += table(rule_rows, "rule_type", "Rule verdict errors by rule type x mode (rule applied in Python)")
    L += table(obs_rows, "obs_type", "Observation errors by observation type x mode")
    L += ["### Tokens, cost, latency per call (measured usage_metadata)", "",
          "| mode | calls | prompt tok (mean) | media tok (mean) | output+thinking tok (mean) | $/call 2026 | $/call 2027 | latency median / max s |",
          "|---|---|---|---|---|---|---|---|"]
    for m in present:
        cs = [c for c in call_rows if c["mode"] == m]
        n = len(cs); lat = sorted(c["latency_s"] for c in cs)
        mean = lambda k: sum(c[k] or 0 for c in cs) / n
        out = sum((c["output_tokens"] or 0) + (c["thought_tokens"] or 0) for c in cs) / n
        L.append(f"| {m} | {n} | {mean('prompt_tokens'):.0f} | {mean('media_tokens'):.0f} | {out:.0f} | {mean('cost_usd'):.5f} | {mean('cost_usd_2027'):.5f} | {lat[n//2]:.1f} / {lat[-1]:.1f} |")
    L += ["", "### Verdicts per rule (expected -> per mode)", "",
          "| item | case | type | window | expected | " + " | ".join(present) + " |", "|---|---|---|---|---|" + "---|" * len(present)]
    for iid, it in items.items():
        for rule in it["rules"]:
            rs = {r["mode"]: r for r in rule_rows if r["item"] == iid and r["case_id"] == rule["case_id"]}
            win = next(iter(rs.values()))["window"] if rs else ""
            cells = [(rs[m]["got"] + ("" if rs[m]["outcome"] == "correct" else (" ✗" if rs[m]["outcome"] == "wrong" else " ?"))) if m in rs else "-" for m in present]
            L.append(f"| {iid} | {rule['case_id']} | {rule['type']} | {win} | {rule['expected']} | " + " | ".join(cells) + " |")
    L += ["", "### Cue timing details (seen & truly present; got vs truth first_visible_s)", ""]
    for r in obs_rows:
        if r["obs_type"].endswith(":timing"):
            L.append(f"- {r['item']} {r['mode']} {r['cue']}: got {r.get('got_s')} vs truth {r.get('truth_s')} -> {r['outcome']}")
    (RES / "summary.md").write_text("\n".join(L))
    print("\n".join(L))


if __name__ == "__main__":
    main()
