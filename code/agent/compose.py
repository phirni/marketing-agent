"""Turn a CasePlan into the eight output.csv columns (deterministic baseline).

Language-model steps (creative analysis, test design, rationale polish) plug in
through `extras`; without them the baseline writes templated text built only
from the numbers in the plan.
"""
from __future__ import annotations

import json
import re

from .data import Dataset
from .metrics import PairMetrics, r2
from .planner import CasePlan

UNIT = {"cost_per_outcome": "USD", "net_value": "USD", "max_confirmed_outcomes": "count"}


def money(x: float) -> str:
    return f"${x:,.2f}".replace(".00", "")


def primary_block(p: PairMetrics, objective: str) -> dict:
    status = p.outcome_status
    if objective == "cost_per_outcome":
        val = r2(p.cpo)
        if status == "confirmed" and p.outcomes == 0:
            status = "unavailable"  # zero denominator
    elif objective == "net_value":
        val = r2(p.net_value)
        if val is None and status == "confirmed":
            status = "unavailable"
    else:
        val = p.outcomes
    return {"name": objective, "value": val if status == "confirmed" else None, "unit": UNIT.get(objective, "USD"), "status": status}


def secondary_block(p: PairMetrics, req: dict) -> dict:
    return {"name": req["secondary_metric"], "value": r2(p.sec_value), "unit": "percent", "status": p.sec_status,
            "operator": req["secondary_operator"], "limit": float(req["secondary_limit_pct"]), "meets_limit": p.meets_limit}


def decision_metrics(cp: CasePlan) -> list[dict]:
    out = []
    alts = {(a["ad_id"], a["scope_id"]): a for a in (cp.plan.alternatives or []) if isinstance(a, dict) and "ad_id" in a}
    for p in cp.pairs:
        if not p.eligible:
            continue
        row = {"ad_variant_id": p.ad_id, "scope": {"scope_id": p.scope_id}, "spend_usd": r2(p.spend),
               "qualifying_outcomes": p.outcomes,
               "primary": primary_block(p, cp.req["objective"]), "secondary": secondary_block(p, cp.req)}
        if p.sec_den is not None and p.sec_status == "confirmed":
            row["secondary"]["numerator"] = p.sec_num
            row["secondary"]["denominator"] = p.sec_den
        c = cp.creative.get((p.ad_id, p.scope_id))
        if c is not None and c.checks:
            row["creative_rule_check"] = {
                "status": c.status, "meets_rule": {"verified_pass": True, "verified_fail": False}.get(c.status),
                "played_window_s": [round(c.window[0], 2), round(c.window[1], 2)] if c.window else None,
                "checks": [{"source_id": x.rule_source, "kind": x.check["kind"], "target": x.check["target"], "result": x.result,
                            "evidence": x.evidence, "method": x.method} for x in c.checks]}
        a = alts.get((p.ad_id, p.scope_id))
        if a:
            row["projection"] = {"block_price_usd": a["price"], "projected_outcomes": a["projected_outcomes"],
                                 "projected_value": r2(a["objective_value"]), "status": "projected",
                                 "method": "floor(price x historical outcomes / historical spend)"}
        out.append(row)
    return out


CONTAMINATION = re.compile(r"expansion|replenish|never used the [\w -]*roster|paced to|refill|not (randomi[sz]ed|random)|"
                           r"self-selected|switched|re-?assigned|outside the (test|assignment)|recorded separately", re.I)


def assignment_status(rows: list[dict]) -> tuple[bool, str]:
    """A comparison is clean only if every arm was randomized and no contamination is recorded."""
    texts = [r["assignment_method"] for r in rows]
    bad = [t for t in texts if CONTAMINATION.search(t)]
    rnd = all(re.search(r"random", t, re.I) for t in texts)
    if bad:
        m = CONTAMINATION.search(bad[0])
        return False, f"assignment not clean ({bad[0][max(0, m.start() - 60):m.end() + 60].strip()})"
    if not rnd:
        return False, "assignment is not described as randomized for every arm"
    return True, "both arms randomized from the same audience"


def ab_findings(ds: Dataset, cp: CasePlan) -> tuple[list[dict], list[dict]]:
    comps, refs = [], []
    req = cp.req
    for cid, rows in sorted(cp.ab_tests.items()):
        arms = {}
        for r in rows:
            d = ds.deliveries[r["delivery_id"]]
            o = ds.outcome_report(d["delivery_id"], req["success_event"], req["as_of"])
            s = ds.secondary_report(d["delivery_id"], req["secondary_metric"], req["as_of"])
            a = arms.setdefault(r["arm_id"], {"deliveries": [], "ad": d["ad_id"], "spend": 0.0, "outcomes": 0, "num": 0, "den": 0,
                                               "o_pending": False, "s_pending": False, "text": r["changed_element"], "held": r["held_fixed"]})
            a["deliveries"].append(d["delivery_id"]); a["spend"] += d["spend_usd"]
            if o and o["count"] is not None:
                a["outcomes"] += o["count"]; refs.append({"source_id": o["report_id"], "detail": f"{r['arm_id']} {d['ad_id']} outcomes {o['count']}"})
            else:
                a["o_pending"] = True
            if s and s["numerator"] is not None:
                a["num"] += s["numerator"]; a["den"] += s["denominator"]
                refs.append({"source_id": s["report_id"], "detail": f"{r['arm_id']} {req['secondary_metric']} {s['numerator']}/{s['denominator']}"})
            else:
                a["s_pending"] = True
        parts, op, lim = [], req["secondary_operator"], float(req["secondary_limit_pct"])
        for arm, a in sorted(arms.items()):
            cpo = a["spend"] / a["outcomes"] if a["outcomes"] and not a["o_pending"] else None
            rate = 100 * a["num"] / a["den"] if a["den"] and not a["s_pending"] else None
            meets = None if rate is None else (rate <= lim + 1e-9 if op == "<=" else rate >= lim - 1e-9)
            parts.append(f"{arm} ({a['ad']}, {'+'.join(a['deliveries'])}): spend {money(a['spend'])}, "
                         f"{'pending' if a['o_pending'] else a['outcomes']} qualifying outcomes"
                         + (f", {money(cpo)} per outcome" if cpo else "")
                         + (f", {req['secondary_metric']} {a['num']}/{a['den']} = {rate:.2f}% ({'meets' if meets else 'misses'} {op}{lim:g}%)" if rate is not None else ", secondary pending"))
        held = sorted({x for a in arms.values() for x in [a["held"]]})
        clean, why = assignment_status(rows)
        changed = sorted({r["changed_element"] for r in rows}, key=lambda t: (len(t), t))
        comps.append({"status": "analyzed", "comparison_id": cid, "arms": sorted(arms),
                      "varied": [changed[-1][:300]], "held_fixed": held[:1],
                      "finding": "; ".join(parts) + "." + ("" if clean else f" The {why}, so the difference cannot be credited to the change."),
                      "assignment_clean": clean})
        refs.insert(0, {"source_id": cid, "detail": "completed comparison visible at cutoff"})
    return comps, refs


def evidence_refs(ds: Dataset, cp: CasePlan) -> list[dict]:
    req = cp.req
    refs = [{"source_id": req["case_id"], "detail": f"budget {money(float(req['budget_usd'] or 0))}, objective {req['objective']}, "
             f"{req['secondary_metric']} {req['secondary_operator']} {req['secondary_limit_pct']}%, cutoff {req['as_of']}"}]
    brief = ds.briefs.get(req["campaign_id"])
    if brief:
        refs.append({"source_id": req["campaign_id"], "detail": f"campaign brief {brief['path']}"})
    funded = {(a.ad_id, a.scope_id) for a in cp.plan.allocations}
    seen_scopes = set()
    for p in cp.pairs:
        if not p.eligible:
            continue
        if p.scope_id not in seen_scopes:
            s = ds.scopes[p.scope_id]
            refs.append({"source_id": p.scope_id, "detail": f"eligible {s['region']} {s['channel']} placement, cap {money(s['max_spend_usd'] or 0)}"})
            seen_scopes.add(p.scope_id)
        for o in p.outcome_reports:
            refs.append({"source_id": o["report_id"], "detail": f"{p.ad_id} in {p.scope_id}: {req['success_event']} "
                         + ("pending" if o["count"] is None else str(o["count"])) + f" reported {o['reported_on']}"})
        for s in p.secondary_reports:
            refs.append({"source_id": s["report_id"], "detail": f"{p.ad_id} in {p.scope_id}: {req['secondary_metric']} "
                         + (f"pending until {s['settles_on']}" if s["numerator"] is None else f"{s['numerator']} of {s['denominator']}")})
        if p.limit:
            refs.append({"source_id": p.limit["limit_id"], "detail": f"{p.ad_id} in {p.scope_id} capped at {money(p.limit['max_spend_usd'])}: {p.limit['reason'][:160]}"})
        if (p.ad_id, p.scope_id) in funded:
            for d in p.deliveries:
                refs.append({"source_id": d["delivery_id"], "detail": f"{p.ad_id} ran in {ds.scopes[p.scope_id]['region']} on {d['delivery_date']}, spent {money(d['spend_usd'])}"})
    # ineligible scopes are cited once as exclusions
    for s in ds.scopes_by_case[req["case_id"]]:
        if not s["eligible"]:
            refs.append({"source_id": s["scope_id"], "detail": f"{s['region']} {s['audience'][:60]} ({s['age_band']}) is not eligible"})
    return refs


def rationale(cp: CasePlan) -> str:
    req = cp.req
    allocs = cp.plan.allocations
    byp = {(p.ad_id, p.scope_id): p for p in cp.pairs}
    if not allocs:
        bits = []
        for p, why in cp.plan.excluded[:3]:
            if p.eligible:
                bits.append(f"{p.ad_id} in {p.scope_id}: {why}")
        return f"Hold the {money(float(req['budget_usd'] or 0))}. No eligible ad clears the evidence and {req['secondary_metric']} checks at the cutoff" + (f" ({'; '.join(bits)})." if bits else ".")
    parts = []
    for a in allocs:
        p = byp.get((a.ad_id, a.scope_id))
        if p is None:
            parts.append(f"{a.ad_id} in {a.scope_id} gets {money(a.usd)}")
            continue
        if req["objective"] == "cost_per_outcome" and p.cpo:
            m = f"{money(p.cpo)} per outcome"
        elif req["objective"] == "net_value" and p.net_value is not None:
            m = f"{money(p.net_value)} historical net value"
        else:
            m = f"{p.outcomes} confirmed outcomes"
        if a.projected:
            m += f", projected {a.projected.get('outcomes')} outcomes"
        rate = f"{p.sec_value:.2f}%" if p.sec_value is not None else "n/a"
        parts.append(f"{a.ad_id} in {a.scope_id} gets {money(a.usd)} ({m}; {req['secondary_metric']} {rate} vs {req['secondary_operator']}{float(req['secondary_limit_pct']):g}%)")
    txt = "Fund " + "; ".join(parts) + "."
    failed = [p for p in cp.pairs if p.eligible and p.meets_limit is False and (p.ad_id, p.scope_id) not in {(a.ad_id, a.scope_id) for a in allocs}]
    pending = [p for p in cp.pairs if p.eligible and p.sec_status == "pending"]
    if failed:
        f = min(failed, key=lambda p: p.cpo or 1e9)
        txt += f" {f.ad_id} in {f.scope_id} misses the {req['secondary_metric']} limit at {f.sec_value:.2f}%."
    if pending:
        txt += " Pending: " + ", ".join(f"{p.ad_id} in {p.scope_id}" for p in pending[:3]) + "; not funded until it settles."
    if cp.plan.unallocated > 0:
        txt += f" {money(cp.plan.unallocated)} stays unallocated because the caps and eligible evidence support no more spend."
    cfail = [(k, c) for k, c in cp.creative.items() if c.status == "verified_fail"]
    cunk = [(k, c) for k, c in cp.creative.items() if c.status == "unknown"]
    for (ad, sid), c in cfail[:2]:
        bad = next(x for x in c.checks if x.result == "fail")
        txt += f" {ad} in {sid} is not booked: the placement rule needs {bad.check['target']} but {bad.evidence}."
    for (ad, sid), c in cunk[:2]:
        txt += f" {ad} in {sid} is held because its creative rule could not be verified ({c.summary()[:120]})."
    if cp.ambiguity:
        txt += f" If the unverified creative check passed, the plan would change to {cp.ambiguity['if_unknown_passed']}."
    txt += " Historical efficiency is an estimate of what the next dollar buys."
    return txt


def creative_recs(cp: CasePlan) -> tuple[list[dict], list[dict]]:
    """Keep/avoid notes straight from verified creative checks (no extra model calls)."""
    recs, refs = [], []
    funded = {(a.ad_id, a.scope_id) for a in cp.plan.allocations}
    for (ad, sid), c in cp.creative.items():
        for x in c.checks:
            if x.result == "unknown":
                continue
            if (ad, sid) in funded and x.result == "pass":
                recs.append({"ad_variant_id": ad, "element": x.check["target"], "proposed_change": f"Keep {x.check['target']} in the served cut; the {sid} placement rule requires it.",
                             "reference": x.evidence[:160], "source_id": x.rule_source})
            elif x.result == "fail" and (ad, sid) not in funded:
                recs.append({"ad_variant_id": ad, "element": x.check["target"], "proposed_change": f"Do not book this cut in {sid}; recut it to satisfy: {x.check['target']}.",
                             "reference": x.evidence[:160], "source_id": x.rule_source})
        for src in sorted({x.rule_source for x in c.checks}):
            refs.append({"source_id": src, "detail": f"creative rule for {ad} in {sid}: {c.status}"})
    return recs[:6], refs


def compose_row(ds: Dataset, cp: CasePlan, extras: dict | None = None) -> dict:
    extras = dict(extras or {})
    recs, crefs = creative_recs(cp)
    extras["creative_recommendations"] = recs + extras.get("creative_recommendations", [])
    extras["evidence_refs"] = crefs + extras.get("evidence_refs", [])
    comps, ab_refs = ab_findings(ds, cp)
    comps += [{k: v for k, v in c.items() if not k.startswith("_") and k != "generated_by"} for c in extras.get("comparisons", [])]
    refs = evidence_refs(ds, cp) + ab_refs + extras.get("evidence_refs", [])
    # de-duplicate source ids, keep first detail
    seen, uniq = set(), []
    for r in refs:
        if r["source_id"] not in seen:
            uniq.append(r); seen.add(r["source_id"])
    j = lambda x: json.dumps(x, ensure_ascii=False, separators=(",", ":"))
    unalloc = cp.plan.unallocated
    return {
        "case_id": cp.req["case_id"],
        "allocations_json": j([{"ad_variant_id": a.ad_id, "scope": {"scope_id": a.scope_id}, "allocation_usd": int(a.usd) if float(a.usd).is_integer() else a.usd} for a in cp.plan.allocations]),
        "unallocated_budget_usd": int(unalloc) if float(unalloc).is_integer() else unalloc,
        "decision_metrics_json": j(decision_metrics(cp)),
        "creative_recommendations_json": j(extras.get("creative_recommendations", [])),
        "comparisons_json": j(comps),
        "evidence_refs_json": j(uniq),
        "rationale": extras.get("rationale") or rationale(cp),
    }
