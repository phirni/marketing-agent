"""Evaluator: python evaluation/main.py --output ../output.csv --requests ../dataset/marketing_requests.csv

Re-derives every check from the raw SQLite files with its own queries (it does
not import the agent), then writes one verdict per case to evaluation.md.

Checks per case
  Evidence  : cited source ids exist and were reported by as_of; funded pairs cite
              their outcome and secondary reports; no post-cutoff numbers used.
  Reasoning : decision-metric values recompute from the cited records; analyzed
              comparisons use the recorded arms; proposed tests carry arms /
              varied / held_fixed / decision_rule, and cost fields when the
              request prices a test.
  Decision  : allocations only to eligible scopes of this case with a delivered
              ad; placement caps, active ad limits and stated shared caps hold;
              budget reconciles; every funded pair has confirmed outcomes and a
              confirmed secondary metric that meets the limit (except option or
              block bookings judged on the request's own projections).
With --reference (sample_output.csv) it also scores allocation agreement.
"""
from __future__ import annotations

import argparse
import sys as _sys
from pathlib import Path as _P
_sys.path.insert(0, str(_P(__file__).resolve().parent))
import csv
import json
import re
import sqlite3
from collections import Counter, defaultdict
from pathlib import Path

HEADER = ["case_id", "allocations_json", "unallocated_budget_usd", "decision_metrics_json",
          "creative_recommendations_json", "comparisons_json", "evidence_refs_json", "rationale"]


def q(db: Path, sql: str, *a):
    con = sqlite3.connect(db); con.row_factory = sqlite3.Row
    try:
        return [dict(r) for r in con.execute(sql, a)]
    finally:
        con.close()


class Raw:
    def __init__(self, root: Path):
        self.root = root
        self.scopes = {r["scope_id"]: r for r in q(root / "case_scopes.sqlite", "select * from case_scopes")}
        self.deliv = q(root / "delivery_report.sqlite", "select * from delivery_report")
        self.outc = q(root / "outcome_reports.sqlite", "select * from outcome_reports")
        self.sec = q(root / "secondary_reports.sqlite", "select * from secondary_reports")
        self.lims = q(root / "ad_limits.sqlite", "select * from ad_limits")
        self.ab = q(root / "ab_tests.sqlite", "select * from ab_tests")
        self.ads = {r["ad_id"]: r for r in q(root / "ads.sqlite", "select * from ads")}
        self.seg = q(root / "video_segment_metrics.sqlite", "select * from video_segment_metrics")
        self.dated = {}
        for r in self.outc + self.sec:
            self.dated[r["report_id"]] = r["reported_on"]
        for r in self.lims:
            self.dated[r["limit_id"]] = max(r["reported_on"], r["effective_on"])
        for r in self.ab:
            self.dated[r["comparison_id"]] = r["reported_on"]
        for r in self.seg:
            self.dated[r["segment_report_id"]] = r["reported_on"]
        self.known = set(self.dated) | set(self.scopes) | {d["delivery_id"] for d in self.deliv} | set(self.ads)

    def pair_stats(self, scope_id, ad_id, event, metric, as_of):
        ds = [d for d in self.deliv if d["scope_id"] == scope_id and d["ad_id"] == ad_id]
        spend = sum(d["spend_usd"] for d in ds)
        outs, num, den, o_ok, s_ok = 0, 0, 0, bool(ds), bool(ds)
        for d in ds:
            rows = sorted([o for o in self.outc if o["delivery_id"] == d["delivery_id"] and o["event"] == event and o["reported_on"] <= as_of
                           and not re.search(r"operational dashboard|placeholder|partial export", o["measurement_definition"] or "", re.I)],
                          key=lambda o: (o["reported_on"], o["report_id"]))
            if not rows or rows[-1]["count"] is None:
                o_ok = False
            else:
                outs += rows[-1]["count"]
            srows = sorted([s for s in self.sec if s["delivery_id"] == d["delivery_id"] and s["metric"] == metric and s["reported_on"] <= as_of],
                           key=lambda s: (s["reported_on"], s["report_id"]))
            if not srows or srows[-1]["numerator"] is None:
                s_ok = False
            else:
                num += srows[-1]["numerator"]; den += srows[-1]["denominator"]
        return {"spend": spend, "outcomes": outs if o_ok else None, "num": num if s_ok else None, "den": den if s_ok else None, "n": len(ds)}

    def active_limit(self, scope_id, ad_id, as_of):
        rows = [l for l in self.lims if l["scope_id"] == scope_id and l["ad_id"] == ad_id and l["effective_on"] <= as_of and l["reported_on"] <= as_of]
        return max(rows, key=lambda l: (l["effective_on"], l["reported_on"])) if rows else None


GENERIC_LIMIT = re.compile(
    r"^(Placement approval for this variant and segment\.|Current signed spend clearance|Current approved ceiling|Approved local backup|"
    r"Earlier provisional|Next allocation window|Provisional clearance before|Revised placement clearance|Signed indivisible|"
    r"Signed account finance|Signed placement clearance for the current rollout\.$|Next-cycle finance|The available stock supports|"
    r"Signed Northeast rollout|Provisional allocation before|Updated operations approval|Next release for|Boston operations|"
    r"The dealer|The creative names the other market)")


def creative_rule_present(raw, req, sid, ad) -> str | None:
    lim = raw.active_limit(sid, ad, req["as_of"])
    if lim and not GENERIC_LIMIT.search(lim["reason"]) and not re.search(r"per arm|test slot|Both slots attach|readout setup", lim["reason"], re.I):
        return lim["limit_id"]
    if re.search(r"Placement approval requires the shipped creative to use", req["question"]):
        return req["case_id"]
    return None


def independent_creative_checks(raw, req, sid, ad, rule_src) -> list[str]:
    """Checks the evaluator can do without a model: slot length, silent cut, caption-only, CTA."""
    probs = []
    lim = raw.active_limit(sid, ad, req["as_of"])
    text = lim["reason"] if lim else ""
    a = raw.ads.get(ad, {})
    m = re.search(r"maximum (\d+(?:\.\d+)?)-second", text)
    if m:
        segs = [s for d in raw.deliv if d["scope_id"] == sid and d["ad_id"] == ad for s in raw.seg if s["delivery_id"] == d["delivery_id"]]
        if segs:
            dur = (max(s["segment_end_ms"] for s in segs) - min(s["segment_start_ms"] for s in segs)) / 1000
            if dur > float(m.group(1)) + 0.05:
                probs.append(f"{ad}@{sid} played {dur:.2f}s > {m.group(1)}s slot")
    if re.search(r"caption-only|no attached image or video", text) and a.get("media_path"):
        probs.append(f"{ad}@{sid} has attached media in a caption-only placement")
    m = re.search(r"uses (Learn More|Book Now|Request a demo|Shop Now|Install Now)", text)
    if m and (a.get("cta") or "").lower() != m.group(1).lower():
        probs.append(f"{ad}@{sid} CTA '{a.get('cta')}' but placement requires '{m.group(1)}'")
    if re.search(r"silent", text, re.I) and a.get("media_path", "").endswith(".mp4"):
        import subprocess
        try:
            import imageio_ffmpeg
            exe = imageio_ffmpeg.get_ffmpeg_exe()
        except Exception:  # noqa: BLE001
            exe = "ffmpeg"
        out = subprocess.run([exe, "-i", str(raw.root / a["media_path"]), "-vn", "-af", "volumedetect", "-f", "null", "-"],
                             capture_output=True, text=True).stderr
        mv = re.search(r"max_volume: (-?\d+(?:\.\d+)?) dB", out)
        if mv and float(mv.group(1)) > -50:
            probs.append(f"{ad}@{sid} is not silent (peak {mv.group(1)} dB) in a silent-cut placement")
    return probs


def meets(v, op, lim):
    return v <= lim + 1e-9 if op == "<=" else v >= lim - 1e-9


def evaluate_case(raw: Raw, req: dict, row: dict, ref: dict | None) -> dict:
    issues = {"evidence": [], "reasoning": [], "decision": []}
    warn = {"evidence": [], "reasoning": [], "decision": []}
    steps = []
    as_of, budget = req["as_of"], float(req["budget_usd"] or 0)
    try:
        allocs = json.loads(row["allocations_json"]); dm = json.loads(row["decision_metrics_json"])
        crs = json.loads(row["creative_recommendations_json"]); comps = json.loads(row["comparisons_json"])
        refs = json.loads(row["evidence_refs_json"])
    except Exception as e:  # noqa: BLE001
        return {"verdict": "FAIL", "issues": {"format": [f"invalid JSON: {e}"]}, "warn": {}, "steps": []}
    for name, v in (("allocations", allocs), ("decision_metrics", dm), ("creative", crs), ("comparisons", comps), ("evidence", refs)):
        if not isinstance(v, list) or any(not isinstance(x, dict) for x in v):
            issues["reasoning"].append(f"{name}_json is not an array of objects")
    unalloc = float(row["unallocated_budget_usd"])
    spent = sum(float(a["allocation_usd"]) for a in allocs)
    steps.append(f"budget {budget:g}: allocated {spent:g} + unallocated {unalloc:g}")
    if abs(spent + unalloc - budget) > 0.01:
        issues["decision"].append(f"budget does not reconcile ({spent:g}+{unalloc:g}!={budget:g})")
    if unalloc < -0.01:
        issues["decision"].append("negative unallocated budget")

    option_mode = "cannot be prorated" in req["question"]
    block_mode = bool(re.search(r"No partial blocks|full-budget alternatives", req["question"]))
    by_scope = defaultdict(float)
    shared = re.search(r"shared cap covers (ad_\d+) and (ad_\d+) together", req["question"])
    for a in allocs:
        sid, ad, usd = a["scope"]["scope_id"], a["ad_variant_id"], float(a["allocation_usd"])
        s = raw.scopes.get(sid)
        if not s or s["case_id"] != req["case_id"]:
            issues["decision"].append(f"{sid} is not a scope of {req['case_id']}"); continue
        if not s["eligible"]:
            issues["decision"].append(f"{sid} is not eligible")
        if raw.ads.get(ad, {}).get("ad_source") != "campaign":
            issues["decision"].append(f"{ad} is not a client campaign ad")
        by_scope[sid] += usd
        lim = raw.active_limit(sid, ad, as_of)
        if lim and usd > lim["max_spend_usd"] + 1e-9:
            issues["decision"].append(f"{ad}@{sid} ${usd:g} exceeds active {lim['limit_id']} ${lim['max_spend_usd']:g}")
        st = raw.pair_stats(sid, ad, req["success_event"], req["secondary_metric"], as_of)
        if st["n"] == 0:
            issues["decision"].append(f"{ad} has no delivery in {sid}"); continue
        if not option_mode:
            if st["outcomes"] is None:
                issues["decision"].append(f"{ad}@{sid} funded without a confirmed outcome report")
            if st["num"] is None or not st["den"]:
                issues["decision"].append(f"{ad}@{sid} funded without a confirmed secondary report")
            elif not meets(round(100 * st["num"] / st["den"], 2), req["secondary_operator"], float(req["secondary_limit_pct"])):
                issues["decision"].append(f"{ad}@{sid} funded but {req['secondary_metric']} {100*st['num']/st['den']:.2f}% misses limit")
        steps.append(f"{ad}@{sid} ${usd:g}: spend {st['spend']:g}, outcomes {st['outcomes']}, secondary {st['num']}/{st['den']}")
        src = creative_rule_present(raw, req, sid, ad)
        if src:
            for pr in independent_creative_checks(raw, req, sid, ad, src):
                issues["decision"].append(f"creative rule {src}: {pr}")
            crc = next((m.get("creative_rule_check") for m in json.loads(row["decision_metrics_json"])
                        if m.get("ad_variant_id") == ad and m.get("scope", {}).get("scope_id") == sid), None)
            if not crc:
                issues["decision"].append(f"{ad}@{sid} funded under creative rule {src} with no creative check reported")
            elif crc.get("status") == "verified_fail":
                issues["decision"].append(f"{ad}@{sid} funded although creative rule {src} failed")
            elif crc.get("status") != "verified_pass":
                issues["decision"].append(f"{ad}@{sid} funded with unverified creative rule {src}")
            else:
                ev = [c for c in crc.get("checks", []) if c.get("method", "").startswith("gemini") and not re.search(r"\d", c.get("evidence", ""))
                      and raw.ads.get(ad, {}).get("media_path", "").endswith(".mp4")]
                if ev:
                    warn["evidence"].append(f"{ad}@{sid} video creative check without timestamp evidence")
                steps.append(f"creative rule {src} verified ({len(crc.get('checks', []))} checks)")
    for sid, tot in by_scope.items():
        cap = raw.scopes[sid]["max_spend_usd"]
        if cap is not None and tot > cap + 1e-9:
            issues["decision"].append(f"{sid} total ${tot:g} exceeds placement cap ${cap:g}")
    if shared:
        dated = [(d, float(v)) for d, v in re.findall(r"shared cap published and effective on (\d{4}-\d{2}-\d{2}) (?:was|is) \$(\d+(?:\.\d+)?)", req["question"])]
        live = sorted(x for x in dated if x[0] <= as_of)
        if live:
            tot = sum(float(a["allocation_usd"]) for a in allocs if a["ad_variant_id"] in shared.groups())
            if tot > live[-1][1] + 1e-9:
                issues["decision"].append(f"shared cap ${live[-1][1]:g} exceeded (${tot:g})")
    if block_mode and len(allocs) > 1:
        issues["decision"].append("more than one block booked")

    # Is money left on the table? (a passing, eligible pair with room while budget remains)
    if unalloc >= 1 and not (option_mode or block_mode):
        for s in [s for s in raw.scopes.values() if s["case_id"] == req["case_id"] and s["eligible"] and (s["max_spend_usd"] or 0) > 0]:
            room = (s["max_spend_usd"] or 0) - by_scope.get(s["scope_id"], 0)
            if room < 1:
                continue
            for ad in sorted({d["ad_id"] for d in raw.deliv if d["scope_id"] == s["scope_id"]}):
                if raw.ads.get(ad, {}).get("ad_source") != "campaign":
                    continue
                lim = raw.active_limit(s["scope_id"], ad, as_of)
                used = sum(float(a["allocation_usd"]) for a in allocs if a["ad_variant_id"] == ad and a["scope"]["scope_id"] == s["scope_id"])
                if lim and lim["max_spend_usd"] - used < 1:
                    continue
                if shared and ad in shared.groups():
                    dated = [(d, float(v)) for d, v in re.findall(r"shared cap published and effective on (\d{4}-\d{2}-\d{2}) (?:was|is) \$(\d+(?:\.\d+)?)", req["question"])]
                    live = sorted(x for x in dated if x[0] <= as_of)
                    if live and live[-1][1] - sum(float(a["allocation_usd"]) for a in allocs if a["ad_variant_id"] in shared.groups()) < 1:
                        continue  # the shared cap is used up
                st = raw.pair_stats(s["scope_id"], ad, req["success_event"], req["secondary_metric"], as_of)
                if st["outcomes"] and st["num"] is not None and st["den"] and meets(round(100 * st["num"] / st["den"], 2), req["secondary_operator"], float(req["secondary_limit_pct"])):
                    m = re.search(r"Require at least (\d+) confirmed outcomes", req["question"])
                    if m and st["outcomes"] < int(m.group(1)):
                        continue
                    warn["decision"].append(f"{ad}@{s['scope_id']} passes checks and has room while ${unalloc:g} is unallocated (check creative/placement rules)")

    # Evidence
    cited = [r.get("source_id") for r in refs]
    for sid in cited:
        if sid in raw.dated and raw.dated[sid] > as_of:
            issues["evidence"].append(f"cites {sid} dated {raw.dated[sid]} after cutoff {as_of}")
        elif sid not in raw.known and not re.match(r"(case|campaign)_\d+$", str(sid)):
            warn["evidence"].append(f"unknown source id {sid}")
    if req["case_id"] not in cited:
        warn["evidence"].append("request not cited")
    for a in allocs:
        if a["scope"]["scope_id"] not in cited:
            warn["evidence"].append(f"funded scope {a['scope']['scope_id']} not cited")

    # Reasoning: metric values recompute
    for m in dm:
        sid, ad = m.get("scope", {}).get("scope_id"), m.get("ad_variant_id")
        if sid not in raw.scopes:
            continue
        st = raw.pair_stats(sid, ad, req["success_event"], req["secondary_metric"], as_of)
        sec = m.get("secondary", {})
        if sec.get("status") == "confirmed" and st["num"] is not None and st["den"]:
            exp = round(100 * st["num"] / st["den"], 2)
            if sec.get("value") is None or abs(float(sec["value"]) - exp) > 0.011:
                issues["reasoning"].append(f"{ad}@{sid} secondary {sec.get('value')} != {exp}")
            if sec.get("meets_limit") is not meets(exp, req["secondary_operator"], float(req["secondary_limit_pct"])):
                issues["reasoning"].append(f"{ad}@{sid} meets_limit flag wrong")
        if sec.get("status") == "confirmed" and st["num"] is None:
            issues["reasoning"].append(f"{ad}@{sid} secondary marked confirmed but not settled at cutoff")
        pri = m.get("primary", {})
        if req["objective"] == "cost_per_outcome" and pri.get("status") == "confirmed" and st["outcomes"]:
            exp = round(st["spend"] / st["outcomes"], 2)
            if pri.get("value") is None or abs(float(pri["value"]) - exp) > 0.011:
                issues["reasoning"].append(f"{ad}@{sid} cost per outcome {pri.get('value')} != {exp}")
    # comparisons
    visible_ab = {}
    funded_or_cited = {d["delivery_id"] for d in raw.deliv if raw.scopes.get(d["scope_id"], {}).get("case_id") == req["case_id"]}
    for t in raw.ab:
        if t["delivery_id"] in funded_or_cited and t["reported_on"] <= as_of:
            visible_ab.setdefault(t["comparison_id"], set()).add(t["arm_id"])
    for c in comps:
        for k in ("arms", "varied", "held_fixed"):
            if not isinstance(c.get(k), list) or not all(isinstance(x, str) for x in c.get(k, [])):
                issues["reasoning"].append(f"comparison {c.get('comparison_id')} {k} must be a list of strings")
        if c.get("status") == "analyzed":
            if c.get("comparison_id") not in visible_ab:
                issues["reasoning"].append(f"analyzed {c.get('comparison_id')} not visible at cutoff for this case")
            elif set(c.get("arms", [])) != visible_ab[c["comparison_id"]]:
                warn["reasoning"].append(f"{c['comparison_id']} arms differ from recorded arms")
            if not c.get("finding"):
                issues["reasoning"].append(f"{c.get('comparison_id')} has no finding")
        elif c.get("status") == "proposed":
            if c.get("comparison_id") is not None:
                issues["reasoning"].append("proposed comparison must have null comparison_id")
            if not c.get("decision_rule"):
                issues["reasoning"].append("proposed comparison without decision_rule")
            if re.search(r"per arm|per-arm", req["question"]) and "estimated_cost_usd" not in c:
                warn["reasoning"].append("request prices a test but no estimated_cost_usd")
    for cid in visible_ab:
        if cid not in {c.get("comparison_id") for c in comps}:
            warn["reasoning"].append(f"visible completed comparison {cid} not reported")
    from requirements_audit import needs_creative, needs_test  # same folder; independent of the agent
    if needs_test(req["question"]) and not any(c.get("status") == "proposed" for c in comps):
        warn["reasoning"].append("request asks for a test but no proposed comparison")
    if needs_creative(req["question"]) and not crs:
        warn["reasoning"].append("request asks about the creative but creative_recommendations_json is empty")
    for r in crs:
        if r.get("support") == "established":
            c = next((c for c in comps if c.get("comparison_id") == r.get("source_id") and c.get("status") == "analyzed"), None)
            if c is None or c.get("assignment_clean") is False:
                issues["reasoning"].append(f"recommendation for {r.get('ad_variant_id')} marked established without a clean completed comparison")
    agree = None
    if ref is not None:
        mine = sorted((a["ad_variant_id"], a["scope"]["scope_id"], float(a["allocation_usd"])) for a in allocs)
        theirs = sorted((a["ad_variant_id"], a["scope"]["scope_id"], float(a["allocation_usd"])) for a in json.loads(ref["allocations_json"]))
        agree = mine == theirs
        if not agree:
            issues["decision"].append(f"allocation differs from worked sample: {theirs}")

    n_iss = sum(len(v) for v in issues.values()); n_warn = sum(len(v) for v in warn.values())
    verdict = "FAIL" if n_iss else ("WARN" if n_warn else "PASS")
    return {"verdict": verdict, "issues": issues, "warn": warn, "steps": steps, "agree": agree}


def main(argv=None):
    here = Path(__file__).resolve().parent
    ap = argparse.ArgumentParser()
    ap.add_argument("--output", default=str(here.parent.parent / "output.csv"))
    ap.add_argument("--requests", default=str(here.parent.parent / "dataset" / "marketing_requests.csv"))
    ap.add_argument("--dataset", default=str(here.parent.parent / "dataset"))
    ap.add_argument("--reference", help="worked plans (sample_output.csv) to score agreement")
    ap.add_argument("--report", default=str(here / "evaluation.md"))
    ap.add_argument("--json", help="also write machine-readable results")
    args = ap.parse_args(argv)
    raw = Raw(Path(args.dataset))
    reqs = {r["case_id"]: r for r in csv.DictReader(open(args.requests, encoding="utf-8"))}
    text = open(args.output, encoding="utf-8").read()
    fmt = []
    if "\r\n" in text:
        fmt.append("CRLF line endings")
    rows = list(csv.DictReader(text.splitlines()))
    if not rows or list(rows[0].keys()) != HEADER:
        fmt.append("header does not match the contract")
    ids = [r["case_id"] for r in rows]
    missing = sorted(set(reqs) - set(ids)); extra = sorted(set(ids) - set(reqs)); dup = [k for k, v in Counter(ids).items() if v > 1]
    if missing: fmt.append(f"missing cases: {missing[:10]}")
    if extra: fmt.append(f"unexpected cases: {extra[:10]}")
    if dup: fmt.append(f"duplicate cases: {dup[:10]}")
    for r in rows:
        for k in HEADER:
            if k.endswith("_json") and "\n" in r[k]:
                fmt.append(f"{r['case_id']} {k} is not single-line"); break
    refs = {r["case_id"]: r for r in csv.DictReader(open(args.reference, encoding="utf-8"))} if args.reference else {}
    results = {r["case_id"]: evaluate_case(raw, reqs[r["case_id"]], r, refs.get(r["case_id"])) for r in rows if r["case_id"] in reqs}
    vc = Counter(v["verdict"] for v in results.values())
    lines = ["# Evaluation report", "",
             f"Output: `{Path(args.output).name}` · Requests: `{Path(args.requests).name}` · Cases evaluated: {len(results)}", "",
             f"Verdicts: PASS {vc.get('PASS',0)} · WARN {vc.get('WARN',0)} · FAIL {vc.get('FAIL',0)}", ""]
    if refs:
        ag = [v["agree"] for v in results.values() if v["agree"] is not None]
        lines += [f"Allocation agreement with worked samples: {sum(ag)}/{len(ag)}", ""]
    lines += ["## File checks", ""] + ([f"- {x}" for x in fmt] or ["- header, case coverage, single-line JSON, LF endings: OK"]) + [""]
    cat = Counter(); wcat = Counter()
    for v in results.values():
        for k, xs in v["issues"].items():
            for x in xs: cat[re.sub(r"(ad|scope|case|delivery|secondary-report|outcome-report|ad-limit)_\d+", r"\1_N", x)[:90]] += 1
        for k, xs in v["warn"].items():
            for x in xs: wcat[re.sub(r"(ad|scope|case|delivery|secondary-report|outcome-report|ad-limit|ab-test)_\d+", r"\1_N", x)[:90]] += 1
    lines += ["## Most common issues", ""] + [f"- {n} × {k}" for k, n in cat.most_common(15)] + [""]
    lines += ["## Most common warnings", ""] + [f"- {n} × {k}" for k, n in wcat.most_common(15)] + [""]
    lines += ["## Verdict per case", "", "| case_id | verdict | evidence | reasoning | decision | steps checked |", "|---|---|---|---|---|---|"]
    def cell(v, k):
        xs = v["issues"].get(k, []) + [f"(warn) {w}" for w in v["warn"].get(k, [])]
        return "; ".join(xs).replace("|", "/") or "ok"
    for cid in sorted(results, key=lambda c: int(c.split("_")[1])):
        v = results[cid]
        lines.append(f"| {cid} | {v['verdict']} | {cell(v,'evidence')} | {cell(v,'reasoning')} | {cell(v,'decision')} | {'; '.join(v['steps']).replace('|','/')} |")
    Path(args.report).write_text("\n".join(lines) + "\n", encoding="utf-8")
    if args.json:
        Path(args.json).write_text(json.dumps(results, indent=1), encoding="utf-8")
    print(f"PASS {vc.get('PASS',0)} WARN {vc.get('WARN',0)} FAIL {vc.get('FAIL',0)} -> {args.report}")
    if fmt:
        print("format:", fmt)


if __name__ == "__main__":
    main()
