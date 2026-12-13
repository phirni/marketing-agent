"""Creative recommendations and missing test designs for requests that ask for them.

Only runs when the request genuinely asks (evaluation/requirements_audit.py) and the
deterministic steps produced nothing. The model writes from a case brief that contains
ONLY evidence visible at the cutoff: the plan and its metrics, ad copy/CTA, saved creative
observations (with timestamps), video segment engagement, and completed comparisons with
both arms. Python then validates every field:
  - ad ids must be client ads of this case (or null for a new idea);
  - source ids must exist and be visible at the cutoff;
  - quoted copy must appear in the ad copy or the saved observations; timestamps must fall
    inside a played window or a reported segment;
  - 'established' is allowed only when a completed comparison isolates that element (its
    changed element mentions it) and its treatment arm met the secondary limit; otherwise the
    recommendation is labelled a hypothesis.
A templated answer is used when no model is available (and is kept for comparison).
"""
from __future__ import annotations

import json
import re

from .data import Dataset
from .planner import CasePlan

SYSTEM = """You are a performance-marketing analyst. Using ONLY the case brief, answer what the request asks about the
creative. Recommend what to keep, edit or make, tied to specific evidence: quote ad copy exactly, cite timestamps from
the observations or segment data, or name the image detail that was observed. Every recommendation needs a source_id from
the brief. Mark support='established' only when a completed comparison in the brief changed exactly that element and its
result supports the recommendation on the primary metric while meeting the secondary limit; otherwise support='hypothesis'
and say what test would establish it. Do not change today's budget allocation; it is fixed. If the request asks for a test
and the brief has none, design one: two arms, one varied element, what stays fixed, and a decision rule on the primary metric
that keeps the secondary limit. Keep each field short and concrete."""

SCHEMA = {"type": "object", "properties": {
    "creative_recommendations": {"type": "array", "items": {"type": "object", "properties": {
        "ad_variant_id": {"type": ["string", "null"]}, "element": {"type": "string"}, "proposed_change": {"type": "string"},
        "reference": {"type": ["string", "null"]}, "source_id": {"type": ["string", "null"]},
        "support": {"type": "string", "enum": ["established", "hypothesis"]}, "support_note": {"type": "string"}},
        "required": ["ad_variant_id", "element", "proposed_change", "reference", "source_id", "support", "support_note"]}},
    "proposed_test": {"type": ["object", "null"], "properties": {
        "arms": {"type": "array", "items": {"type": "string"}}, "varied": {"type": "array", "items": {"type": "string"}},
        "held_fixed": {"type": "array", "items": {"type": "string"}}, "decision_rule": {"type": "string"}},
        "required": ["arms", "varied", "held_fixed", "decision_rule"]},
    "answer_note": {"type": "string"}},
    "required": ["creative_recommendations", "proposed_test", "answer_note"]}

TS = re.compile(r"(\d{1,2}):(\d{2}(?:\.\d+)?)|(\d+(?:\.\d+)?)\s*s\b")


def _ts_seconds(ref: str) -> list[float]:
    out = []
    for m in TS.finditer(ref or ""):
        out.append(int(m.group(1)) * 60 + float(m.group(2)) if m.group(1) else float(m.group(3)))
    return out


def case_brief(ds: Dataset, cp: CasePlan, comps: list[dict]) -> tuple[str, dict]:
    """Text brief + the facts Python uses to validate the answer."""
    req = cp.req
    facts = {"ads": set(), "sources": {req["case_id"]}, "texts": [], "windows": [], "comparisons": {}}
    L = [f"REQUEST ({req['case_id']}, cutoff {req['as_of']}): {req['question']}",
         f"Objective: {req['objective']} on {req['success_event']}; secondary limit {req['secondary_metric']} {req['secondary_operator']} {req['secondary_limit_pct']}%.",
         "", "TODAY'S ALLOCATION (fixed): " + ("; ".join(f"{a.ad_id} in {a.scope_id} ${a.usd:g}" for a in cp.plan.allocations) or "nothing funded")
         + f"; unallocated ${cp.plan.unallocated:g}.", "", "CANDIDATES (visible evidence):"]
    for p in cp.pairs:
        if not p.eligible:
            continue
        facts["ads"].add(p.ad_id)
        why = next((w for q, w in cp.plan.excluded if q is p), None)
        m = (f"{p.outcomes} outcomes on ${p.spend:g}" + (f" (${p.cpo:.2f} each)" if p.cpo else "")) if p.outcome_status == "confirmed" else f"outcome {p.outcome_status}"
        sec = f"{p.sec_num}/{p.sec_den} = {p.sec_value:.2f}%" if p.sec_value is not None else p.sec_status
        L.append(f"- {p.ad_id} in {p.scope_id}: {m}; {req['secondary_metric']} {sec}; " + (f"excluded: {why}" if why else "eligible"))
        for o in p.outcome_reports + p.secondary_reports:
            facts["sources"].add(o["report_id"])
        if p.limit:
            facts["sources"].add(p.limit["limit_id"])
        for d in p.deliveries:
            facts["sources"].add(d["delivery_id"])
            segs = ds.segments_for(d["delivery_id"], req["as_of"])
            if segs:
                facts["windows"].append((segs[0]["segment_start_ms"] / 1000, segs[-1]["segment_end_ms"] / 1000))
                L.append("  segments " + "; ".join(f"{s['segment_report_id']} {s['segment_start_ms']/1000:.2f}-{s['segment_end_ms']/1000:.2f}s "
                                                    f"plays {s['playbacks_at_start']}->{s['playbacks_at_end']}, CTA clicks {s['cta_clicks']}" for s in segs))
                facts["sources"].update(s["segment_report_id"] for s in segs)
    L += ["", "ADS:"]
    for ad_id in sorted(facts["ads"]):
        a = ds.ads[ad_id]
        media = "none (text only)" if not a["media_path"] else ("video" if a["media_path"].endswith(".mp4") else "image")
        L.append(f"- {ad_id}: copy “{a['ad_copy']}”; CTA “{a['cta']}”; media {media}")
        facts["texts"].append(a["ad_copy"] or ""); facts["texts"].append(a["cta"] or "")
        facts["sources"].add(ad_id)
    peers = [a for a in ds.ads.values() if a["campaign_id"] == req["campaign_id"] and a["ad_source"] == "peer"]
    if peers:
        L += ["", "PEER ADS (other brands; ideas only, not benchmarks unless goal and measurement match):"]
        for a in peers:
            media = "none" if not a["media_path"] else ("video" if a["media_path"].endswith(".mp4") else "image")
            L.append(f"- {a['ad_id']} ({a['brand']}): copy “{a['ad_copy']}”; CTA “{a['cta']}”; media {media}")
            facts["texts"] += [a["ad_copy"] or "", a["brand"]]; facts["sources"].add(a["ad_id"])
    obs = [(k, c) for k, c in cp.creative.items()]
    if obs:
        L += ["", "SAVED CREATIVE OBSERVATIONS (model-observed in the played window, rules applied in Python):"]
        for (ad, sid), c in obs:
            if c.window:
                facts["windows"].append(tuple(c.window))
            L.append(f"- {ad} in {sid} [{c.status}]" + (f" played {c.window[0]:.2f}-{c.window[1]:.2f}s" if c.window else ""))
            for x in c.checks:
                L.append(f"    {x.rule_source}: {x.check['kind']} '{x.check['target']}' -> {x.result}: {x.evidence}")
                facts["texts"] += [x.evidence, x.check["target"], x.rule_text]; facts["sources"].add(x.rule_source)
    analyzed = [c for c in comps if c.get("status") == "analyzed"]
    if analyzed:
        L += ["", "COMPLETED COMPARISONS:"]
        for c in analyzed:
            assign = "; ".join(sorted({r["assignment_method"] for r in ds.ab_by_id.get(c["comparison_id"], [])}))[:500]
            from .treatment import comparison_scope
            scope, why_s = comparison_scope(ds, ds.ab_by_id.get(c["comparison_id"], []))
            facts.setdefault("scope", {})[c["comparison_id"]] = scope
            L.append(f"  TRUST CHECK (Python): scope {scope}" + (f" ({'; '.join(why_s)}); credit only the whole version, not any single element." if scope == "full_version" else ""))
            L.append(f"- {c['comparison_id']}: changed: {'; '.join(c['varied'])}. Held fixed: {'; '.join(c['held_fixed'])}. "
                     f"Assignment: {assign}. Result: {c['finding']}")
            facts["sources"].add(c["comparison_id"]); facts["comparisons"][c["comparison_id"]] = c
            facts["texts"] += [c["finding"], " ".join(c["varied"]), assign]
    return "\n".join(L), facts


def validate(ans: dict, facts: dict, cp: CasePlan) -> tuple[list[dict], dict | None, list[str]]:
    notes, recs = [], []
    norm = lambda x: re.sub(r"[^a-z0-9$%. ]+", " ", (x or "").lower().replace("’", "'"))
    hay = " ".join(norm(t) for t in facts["texts"])
    hay_words = set(hay.split())

    def supported(q: str) -> bool:
        nq = " ".join(norm(q).split()).strip(" .")
        if nq in " ".join(hay.split()):
            return True
        w = [x for x in nq.split() if len(x) > 2]
        return bool(w) and sum(x.strip(".") in hay_words or x in hay_words for x in w) / len(w) >= 0.85
    for r in ans.get("creative_recommendations", [])[:4]:
        r = dict(r)
        if r.get("ad_variant_id") not in facts["ads"]:
            if r.get("ad_variant_id") is not None:
                notes.append(f"dropped unknown ad id {r.get('ad_variant_id')}")
            r["ad_variant_id"] = None
        if r.get("source_id") not in facts["sources"]:
            notes.append(f"source {r.get('source_id')} not in brief -> removed")
            r["source_id"] = None
        ref = r.get("reference") or ""
        quotes = re.findall(r"[“\"']([^”\"']{6,})[”\"']", ref)
        if quotes and not all(supported(q) for q in quotes):
            notes.append(f"unverified quote in reference -> removed: {ref[:60]}")
            r["reference"] = None
        secs = _ts_seconds(ref)
        if secs and facts["windows"] and not all(any(lo - 0.3 <= t <= hi + 0.3 for lo, hi in facts["windows"]) for t in secs):
            notes.append(f"timestamp outside played windows -> removed: {ref[:60]}")
            r["reference"] = None
        if r.get("support") == "established" and facts.get("scope", {}).get(r.get("source_id")) == "full_version":
            r["support"] = "hypothesis"
            r["support_note"] = (r.get("support_note") or "") + " (Python: the comparison changed the whole version, so no single element is established.)"
        if r.get("support") == "established":
            comp = facts["comparisons"].get(r.get("source_id"))
            el = (r.get("element") or "").lower()
            isolated = comp and comp.get("assignment_clean", False) and \
                any(w in " ".join(comp["varied"]).lower() for w in re.findall(r"[a-z]{4,}", el.replace("_", " ")))
            if not isolated or "misses" in comp.get("finding", "") or "pending" in comp.get("finding", ""):
                r["support"] = "hypothesis"
                r["support_note"] = (r.get("support_note") or "") + " (Python: no completed comparison isolates this element, so it is a hypothesis.)"
        full = any(v == "full_version" for v in facts.get("scope", {}).values())
        pc = (r.get("proposed_change") or "") + " " + (r.get("support_note") or "")
        if full and (re.search(r"attributable to|is due to|caused by|drove the|winning (creative|element)|the difference is .* (cover|image|copy|cta)", pc, re.I)
                     or (re.search(r"under-?performed|out-?performed|lost to|beat", pc, re.I)
                         and re.search(r"\b(cover|image|headline|opening|caption|cta|button|line)\b", (r.get("element") or "") + " " + (r.get("proposed_change") or ""), re.I))):
            notes.append(f"dropped: credits a single element of a full-version comparison: {pc[:80]}")
            continue
        failed = {k[0]: c for k, c in cp.creative.items() if c.status == "verified_fail"}
        if r.get("ad_variant_id") in failed and re.search(r"^\s*(keep|retain)\b", r.get("proposed_change") or "", re.I):
            fails = " ".join(x.check["target"].lower() for x in failed[r["ad_variant_id"]].checks if x.result == "fail")
            if any(w in fails for w in re.findall(r"[a-z]{5,}", (r.get("element") or "").lower())):
                notes.append(f"dropped: keeps an element that fails the placement rule: {r.get('element')}")
                continue
        forbidden = [x.check["target"] for c in cp.creative.values() for x in c.checks
                     if x.check["kind"] in ("visual_absent", "onscreen_text_absent", "copy_must_not_mention")]
        hit = next((f for f in forbidden for qf in re.findall(r"[\"“']([^\"”']{4,})[\"”']", f) or [f]
                    if qf.lower().strip() in (r.get("proposed_change") or "").lower()), None)
        if hit and re.search(r"\b(add|adding|keep|retain|reinforce|include|show)\b", r.get("proposed_change") or "", re.I):
            notes.append(f"dropped: proposes an element the placement rule forbids ({hit})")
            continue
        pend = next((p for p in cp.pairs if p.ad_id == r.get("ad_variant_id") and p.sec_status == "pending"), None)
        if pend and "settle" not in (r.get("proposed_change") or "").lower():
            r["proposed_change"] = (r.get("proposed_change") or "").rstrip(".") + \
                f". Apply only after its {cp.req['secondary_metric']} settles {cp.req['secondary_operator']} {float(cp.req['secondary_limit_pct']):g}%."
        if r.get("element") and r.get("proposed_change"):
            recs.append(r)
    test = ans.get("proposed_test")
    if test and not (test.get("arms") and test.get("varied") and test.get("decision_rule")):
        test = None
    return recs, test, notes


def template_answer(ds: Dataset, cp: CasePlan, comps: list[dict]) -> tuple[list[dict], dict | None]:
    """Deterministic fallback: keep the funded ad's verified elements, or its first copy line."""
    recs = []
    for a in cp.plan.allocations[:1]:
        c = cp.creative.get((a.ad_id, a.scope_id))
        if c and c.checks:
            x = next(x for x in c.checks if x.result == "pass")
            recs.append({"ad_variant_id": a.ad_id, "element": x.check["target"], "proposed_change": "Keep this element in the served creative.",
                         "reference": x.evidence[:120], "source_id": x.rule_source, "support": "hypothesis", "support_note": "Required by the placement rule."})
        else:
            first = re.split(r"(?<=[.!?])\s+", ds.ads[a.ad_id]["ad_copy"] or "")[0]
            recs.append({"ad_variant_id": a.ad_id, "element": "opening line of the copy", "proposed_change": "Keep the current opening line; test changes in a controlled A/B.",
                         "reference": first[:120], "source_id": a.ad_id, "support": "hypothesis", "support_note": "Not isolated by a completed comparison."})
    return recs, None


def answer(gem, ds: Dataset, cp: CasePlan, comps: list[dict], need_creative: bool, need_test: bool) -> dict:
    brief, facts = case_brief(ds, cp, comps)
    asks = []
    if need_creative:
        asks.append("creative recommendations")
    if need_test:
        asks.append("a proposed test (the brief has none)")
    text = brief + "\n\nPROVIDE: " + " and ".join(asks) + "."
    res = None
    if gem is not None:
        key = gem.key_for("creative-answer-v4", gem.model, SYSTEM, SCHEMA, text)
        res = gem.generate_json(key=key, payload={"text": text}, system=SYSTEM, schema=SCHEMA, purpose="creative_answer")
    tmpl_recs, _ = template_answer(ds, cp, comps)
    if res is None:
        return {"recs": tmpl_recs if need_creative else [], "test": None, "source": "template", "template": tmpl_recs, "notes": []}
    recs, test, notes = validate(res, facts, cp)
    return {"recs": recs if need_creative else [], "test": test if need_test else None, "source": "model", "template": tmpl_recs,
            "notes": notes, "answer_note": res.get("answer_note", "")}
