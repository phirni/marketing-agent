"""Proposed A/B tests: templated design + priced feasibility.

Design (template, no model call): what varies comes from the request (draft creative
question in quotes, 'test that ...' phrase) or from evidence (best CTA segment of a
video, a failed creative rule); everything else is held fixed; the decision rule is
the client's primary metric with the secondary limit.

Feasibility: when the request or a signed note prices the test, Gemini extracts the
terms as JSON (text only, cached) and Python does the arithmetic: cost of both arms +
one-time fees vs the balance after rollout, and result date = start + delivery days +
review days vs the requested date.
"""
from __future__ import annotations

import math
import re
from datetime import date, timedelta

from .data import Dataset
from .planner import CasePlan

ASK_TEST = re.compile(r"\b(propose|proposed|recommend|design|draft|specify|sketch|suggest)\b[^.?]*\b(test|comparison|experiment|A/B)\b|"
                      r"\bfollow-up (A/B )?test\b|\bnext test\b|\btest (should|would)\b|\bwhat to test\b|\bhow would you test\b|"
                      r"\bwhat should a follow-up isolate\b|\bnext creative test\b|\bidea from the peer creative\b|\bclean comparison\b|\bcontrolled (next )?test\b|\bexperiment\b", re.I)

TERMS_SYSTEM = """Extract test-slot terms from advertising notes into JSON. Copy numbers exactly; use null when a value is not stated.
For each distinct slot option: start_date (YYYY-MM-DD; if the text says a clearance begins on a date, that is the earliest start),
media_per_arm_usd, total_media_usd (only if the note quotes one total for both arms), one_time_fee_usd,
required_per_arm (people/recipients each arm must book), available_per_arm (total unique available per arm),
per_arm_per_day (how many can be assigned or delivered per arm per day), review_days (days to wait after delivery).
Also extract result_needed_by (YYYY-MM-DD) from the request if it asks for a result or review by a date, and
min_media_per_arm_usd if the request states a minimum per arm."""
TERMS_SCHEMA = {"type": "object", "properties": {
    "slots": {"type": "array", "items": {"type": "object", "properties": {
        "name": {"type": "string"}, "start_date": {"type": ["string", "null"]}, "media_per_arm_usd": {"type": ["number", "null"]},
        "total_media_usd": {"type": ["number", "null"]}, "one_time_fee_usd": {"type": ["number", "null"]},
        "required_per_arm": {"type": ["number", "null"]}, "available_per_arm": {"type": ["number", "null"]},
        "per_arm_per_day": {"type": ["number", "null"]}, "review_days": {"type": ["number", "null"]}}, "required": ["name"]}},
    "result_needed_by": {"type": ["string", "null"]}, "min_media_per_arm_usd": {"type": ["number", "null"]}},
    "required": ["slots"]}

PRICE_HINT = re.compile(r"per arm|per-arm|each arm|setup|fee|by (January|February|March|April|May|June|July|August|September|October|November|December) \d+|"
                        r"settle by|report by|result (date|by)|signed (test|production|New York placement) (inventory|note|quote)", re.I)


def wants_test(req: dict) -> bool:
    q = req["question"]
    if re.search(r"Recommend a follow-up creative test for ad_\d+ only if", q):
        return True
    return bool(ASK_TEST.search(q))


def metric_phrase(req: dict) -> str:
    return {"cost_per_outcome": f"cost per {req['success_event'].replace('_', ' ')} falls",
            "max_confirmed_outcomes": f"confirmed {req['success_event'].replace('_', ' ')} count rises",
            "net_value": "net value per dollar rises"}.get(req["objective"], "the primary metric improves")


def test_notes(ds: Dataset, cp: CasePlan) -> list[dict]:
    notes = []
    for s in ds.scopes_by_case[cp.req["case_id"]]:
        for (sid, ad), lims in ds.limits.items():
            if sid != s["scope_id"]:
                continue
            for l in lims:
                if l["reported_on"] <= cp.req["as_of"] and l["effective_on"] <= cp.req["as_of"] and re.search(r"per arm|test slot|slot|arm", l["reason"]) \
                        and re.search(r"\$\d", l["reason"]) and re.search(r"arm", l["reason"]):
                    notes.append(l)
    # keep only the latest note per (scope, ad)
    latest = {}
    for l in notes:
        k = (l["scope_id"], l["ad_id"])
        if k not in latest or (l["effective_on"], l["reported_on"]) > (latest[k]["effective_on"], latest[k]["reported_on"]):
            latest[k] = l
    uniq, seen = [], set()
    for l in latest.values():
        if l["reason"] not in seen:
            uniq.append(l); seen.add(l["reason"])
    return uniq


_N = r"\$\s?(\d[\d,]*(?:\.\d+)?)"


def _num(x: str) -> float:
    return float(x.replace(",", ""))


def stated_prices(text: str) -> dict:
    """Prices stated in plain text (request or signed note): media per arm, one-time fee, 'no setup charge'."""
    t = text or ""
    per_arm = None
    for pat in (r"at least " + _N + r" of media per arm", _N + r" of media (?:per|for each) arm", r"media floor is " + _N + r" for each arm",
                r"[Mm]edia is " + _N + r" per arm", _N + r"[ -]per[ -]arm(?! minimum)?", _N + r"[ -]per[ -]arm"):
        m = re.search(pat, t)
        if m:
            per_arm = _num(m.group(1)); break
    fee = None
    for pat in (r"one-time " + _N + r"(?:\s+[\w-]+)?\s+(?:fee|setup|charge)", r"one-time (?:setup |readout |production )?(?:fee|charge) of " + _N,
                r"(?:readout |experiment |production )?setup (?:fee )?(?:is|of) " + _N + r"(?: once)?", _N + r" (?:one-time )?(?:setup|readout) fee",
                r"plus (?:a )?" + _N + r" (?:one-time )?(?:setup|fee)"):
        m = re.search(pat, t, re.I)
        if m:
            fee = _num(m.group(1)); break
    no_fee = bool(re.search(r"no (?:setup|one-time) (?:charge|fee)", t, re.I))
    return {"per_arm": per_arm, "fee": fee, "no_fee": no_fee}


def slot_cost(slot: dict, stated: dict, min_per_arm: float | None = None) -> tuple[float | None, str]:
    """Total cost of running both arms in one slot, and how it was computed.

    - A quoted total for the slot is all-in: no fee is added on top of it.
    - Otherwise: 2 x media per arm (slot quote, else the stated minimum) + the one-time fee. The fee comes from the
      slot's own terms when present, else from the stated text; 'no setup charge' means zero. A fee mentioned in both
      places is counted once.
    """
    if slot.get("total_media_usd") is not None:
        return float(slot["total_media_usd"]), "quoted total (all-in)"
    per_arm = slot.get("media_per_arm_usd") or stated.get("per_arm") or min_per_arm
    if per_arm is None:
        return None, "no price stated"
    if slot.get("one_time_fee_usd") not in (None, 0):
        fee, src = float(slot["one_time_fee_usd"]), "slot terms"
    elif stated.get("no_fee"):
        fee, src = 0.0, "no setup charge"
    elif stated.get("fee") is not None:
        fee, src = float(stated["fee"]), "stated one-time fee"
    else:
        fee, src = float(slot.get("one_time_fee_usd") or 0), "no fee stated"
    return 2 * per_arm + fee, f"2 x ${per_arm:g} per arm + ${fee:g} one-time ({src})"


def feasibility(gem, ds: Dataset, cp: CasePlan) -> tuple[dict | None, list[dict]]:
    req = cp.req
    notes = test_notes(ds, cp)
    if not (notes or PRICE_HINT.search(req["question"])):
        return None, []
    refs = [{"source_id": l["limit_id"], "detail": "signed test terms used for cost and timing"} for l in notes]
    text = "REQUEST:\n" + req["question"] + "".join(f"\n\nNOTE {l['limit_id']} (effective {l['effective_on']}):\n{l['reason']}" for l in notes)
    terms = None
    if gem is not None:
        key = gem.key_for("terms-v1", gem.model, TERMS_SYSTEM, TERMS_SCHEMA, text)
        terms = gem.generate_json(key=key, payload={"text": text}, system=TERMS_SYSTEM,
                                  schema=TERMS_SCHEMA, purpose="test_terms", thinking="low")
    prices = stated_prices(req["question"] + " " + " ".join(l["reason"] for l in notes))
    if terms is not None and not any((x.get("media_per_arm_usd") or x.get("total_media_usd")) for x in terms.get("slots", [])) \
            and not terms.get("min_media_per_arm_usd"):
        terms = None  # extraction found no price; use the prices stated in the text below
    if terms is None:
        if prices["per_arm"] is None:
            return {"status": "terms_unavailable"}, refs
        terms = {"slots": [{"name": "test slot"}], "result_needed_by": None}
    terms["slots"] = [x for x in terms.get("slots", []) if not re.search(r"rollout", x.get("name") or "", re.I)]  # rollout placements are not test slots
    if not terms.get("slots") and (terms.get("min_media_per_arm_usd") or prices["per_arm"]):
        terms["slots"] = [{"name": "test slot"}]
    avail = cp.plan.unallocated
    note_text = " ".join(l["reason"] for l in notes) + " " + req["question"]
    yr = int(req["as_of"][:4])
    months = {m: i + 1 for i, m in enumerate(["January", "February", "March", "April", "May", "June", "July", "August",
                                              "September", "October", "November", "December"])}
    stated = None  # slot start stated in the signed notes takes precedence over the model's reading
    m = re.search(r"(?:test slot is|Start|slot starts?|starting)\s+(January|February|March|April|May|June|July|August|September|October|November|December) (\d{1,2})", note_text)
    if m:
        stated = date(yr, months[m.group(1)], int(m.group(2)))
    m2 = re.search(r"clearance for the new [\w ]+ begins (\d{4}-\d{2}-\d{2})", note_text)
    if m2:
        stated = max(stated, date.fromisoformat(m2.group(1))) if stated else date.fromisoformat(m2.group(1))
    out_slots = []
    for s in terms.get("slots", []):
        cost, basis = slot_cost(s, prices, terms.get("min_media_per_arm_usd"))
        row = {"slot": s.get("name"), "estimated_cost_usd": None if cost is None else round(cost, 2), "cost_basis": basis,
               "available_for_test_usd": round(avail, 2), "fits_budget": None if cost is None else cost <= avail + 1e-9}
        if cost is not None and cost > avail + 1e-9:
            row["shortfall_usd"] = round(cost - avail, 2)
        req_n, av, per_day = s.get("required_per_arm"), s.get("available_per_arm"), s.get("per_arm_per_day")
        if req_n is not None and av is not None:
            row["sample_per_arm"] = {"required": req_n, "available": av, "enough": av >= req_n}
        start = None
        try:
            start = date.fromisoformat(s["start_date"]) if s.get("start_date") else None
        except ValueError:
            start = None
        if stated and (start is None or start < stated):
            start = stated
        if start is not None and start < date.fromisoformat(req["as_of"]):
            start = date.fromisoformat(req["as_of"])
        if start is not None:
            row["earliest_start"] = start.isoformat()
        if req_n and per_day and start is not None:
            ddays = math.ceil(req_n / per_day)
            rdays = int(s.get("review_days") or 0)
            result = start + timedelta(days=ddays + rdays)
            row["timing"] = {"start": start.isoformat(), "delivery_days": ddays, "review_days": rdays, "result_date": result.isoformat()}
            row["expected_readout"] = result.isoformat()
            if terms.get("result_needed_by"):
                row["fits_deadline"] = result <= date.fromisoformat(terms["result_needed_by"])
        ok = [row.get("fits_budget"), row.get("sample_per_arm", {}).get("enough"), row.get("fits_deadline")]
        row["feasible"] = all(x is not False for x in ok) and row.get("fits_budget") is not None
        out_slots.append(row)
    feas_rows = [r for r in out_slots if r["feasible"]]
    # choose the feasible slot (largest sample if several fit); otherwise report the cheapest option
    chosen = max(feas_rows, key=lambda r: (r.get("sample_per_arm", {}).get("required") or 0)) if feas_rows else \
        (min(out_slots, key=lambda r: r["estimated_cost_usd"] if r["estimated_cost_usd"] is not None else 1e9) if out_slots else None)
    keys = ("slot", "estimated_cost_usd", "cost_basis", "available_for_test_usd", "fits_budget", "shortfall_usd", "fits_deadline",
            "sample_per_arm", "timing", "earliest_start", "expected_readout")
    for r in out_slots:
        b = []
        if r.get("fits_budget") is False:
            b.append(f"costs ${r['estimated_cost_usd']:g} vs ${r['available_for_test_usd']:g} available (short ${r['shortfall_usd']:g})")
        sp = r.get("sample_per_arm")
        if sp and not sp["enough"]:
            b.append(f"needs {sp['required']:g} per arm but only {sp['available']:g} are approved")
        if r.get("fits_deadline") is False:
            b.append(f"reads out {r['expected_readout']}, after the {terms.get('result_needed_by')} deadline")
        r["blockers"] = b
    ch = {k: chosen[k] for k in keys if chosen and k in chosen}
    if chosen:
        ch["blockers"] = chosen["blockers"]
    return {"slots": out_slots, "result_needed_by": terms.get("result_needed_by"), "any_feasible": bool(feas_rows),
            "chosen": ch}, refs


def feasibility_summary(feas: dict | None) -> str | None:
    """One sentence Python states about whether the test can run, and why not."""
    if not feas or not feas.get("slots"):
        return None
    if feas.get("any_feasible"):
        c = feas["chosen"]
        return (f"Feasible: {c.get('slot') or 'the test slot'} costs ${c.get('estimated_cost_usd'):g} of ${c.get('available_for_test_usd'):g} available"
                + (f", starts {c['earliest_start']}" if c.get("earliest_start") else "")
                + (f", reads out {c['expected_readout']}" if c.get("expected_readout") else "") + ".")
    parts = [f"{r.get('slot') or 'the test slot'} " + " and ".join(r["blockers"]) for r in feas["slots"]]
    return "Not runnable today: " + "; ".join(parts) + "."


def _best_segment(ds: Dataset, cp: CasePlan, ad_id: str):
    best = None
    for p in cp.pairs:
        if p.ad_id != ad_id:
            continue
        for d in p.deliveries:
            for s in ds.segments_for(d["delivery_id"], cp.req["as_of"]):
                if s["cta_clicks"] is None:
                    continue
                rate = s["cta_clicks"] / max(1, (s["segment_end_ms"] - s["segment_start_ms"]) / 1000)
                if best is None or rate > best[0]:
                    best = (rate, s)
    return best[1] if best else None


def ts(ms: int) -> str:
    s = ms / 1000
    return f"{int(s // 60):02d}:{s % 60:05.2f}".replace(".00", "")


def peer_reference(ds: Dataset, cp: CasePlan):
    """'Use delivery_X as the reference extract': judge whether the peer result is a usable benchmark and take one idea."""
    req = cp.req
    m = re.search(r"Use (delivery_\d+) as the reference extract", req["question"])
    if not m or m.group(1) not in ds.deliveries:
        return None
    d = ds.deliveries[m.group(1)]
    ad = ds.ads.get(d["ad_id"], {})
    outs = [o for o in ds.outcomes.get(d["delivery_id"], []) if o["reported_on"] <= req["as_of"]]
    events = sorted({o["event"] for o in outs})
    same_goal = req["success_event"] in events
    ctr = d["clicks"] / d["impressions"] if d["impressions"] else None
    first = re.split(r"(?<=[.!?])\s+", (ad.get("ad_copy") or "").strip())[0][:140]
    why = []
    if ad.get("ad_source") == "peer":
        why.append(f"{ad.get('brand')} is a peer brand")
    if not same_goal:
        why.append(f"its outcome is {', '.join(events) or 'not reported'}, not the client's {req['success_event']}")
    defs = "; ".join(sorted({o["measurement_definition"] for o in outs if o["measurement_definition"]}))[:200]
    usable = same_goal and ad.get("ad_source") != "peer"
    refs = [{"source_id": d["delivery_id"], "detail": f"reference extract: {ad.get('brand')} {d['ad_id']}, {d['clicks']} clicks / {d['impressions']} impressions"
             + (f" ({100*ctr:.2f}% CTR)" if ctr is not None else "")}] + \
           [{"source_id": o["report_id"], "detail": f"{o['event']} {o['count']} ({(o['measurement_definition'] or '')[:90]})"} for o in outs[:3]] + \
           [{"source_id": d["ad_id"], "detail": f"peer copy: {first}"}]
    return {"delivery": d, "ad": ad, "usable": usable, "why": why, "defs": defs, "first": first, "ctr": ctr, "refs": refs}


def propose(gem, ds: Dataset, cp: CasePlan) -> tuple[list[dict], list[dict], list[dict]]:
    """Returns (comparisons, creative_recommendations, evidence_refs)."""
    req = cp.req
    if not wants_test(req):
        return [], [], []
    q = req["question"]
    peer = peer_reference(ds, cp)
    if peer:
        base = cp.plan.allocations[0].ad_id if cp.plan.allocations else None
        idea = f"a line borrowing the peer's angle: “{peer['first']}”"
        rec = {"ad_variant_id": base, "element": "primary copy (first line)", "proposed_change": f"Test {idea}, rewritten for the client's offer.",
               "reference": peer["first"], "source_id": peer["ad"].get("ad_id"),
               "benchmark_usable": peer["usable"],
               "benchmark_note": ("Not a usable target: " + "; ".join(peer["why"]) + ". Use it only as a creative idea.") if not peer["usable"]
               else "Comparable goal and measurement; usable as a reference."}
        sec = f"{req['secondary_metric'].replace('_', ' ')} stays {req['secondary_operator']} {float(req['secondary_limit_pct']):g}%"
        comp = {"status": "proposed", "comparison_id": None,
                "arms": [f"A: current {base}" if base else "A: current creative", f"B: {base or 'current creative'} with {idea}"],
                "varied": ["first line of the copy (peer-inspired)"],
                "held_fixed": ["audience", "placement", "offer", "CTA", "destination", "spend per arm", "delivery dates"],
                "decision_rule": f"Set the target from the client's own control arm, not the peer extract. Switch to B only if {metric_phrase(req)} and {sec} after both arms settle.",
                "affects_todays_allocation": False, "_origin": "peer-copy"}
        return [comp], [rec], peer["refs"]
    funded = [a.ad_id for a in cp.plan.allocations]
    m0 = re.search(r"Recommend a follow-up creative test for (ad_\d+) only if the current cohort has a settled count of zero", q)
    recs, refs = [], []
    if m0:
        ad = m0.group(1)
        p = next((p for p in cp.pairs if p.ad_id == ad and p.eligible), None)
        if p is None or p.outcome_status != "confirmed" or p.outcomes != 0:
            why = "pending" if p is not None and p.outcome_status == "pending" else (f"{p.outcomes}" if p is not None else "no cohort")
            return ([{"status": "proposed", "comparison_id": None, "arms": [], "varied": [], "held_fixed": [], "_origin": "segment",
                      "decision_rule": f"No follow-up test for {ad}: the account note requires a settled count of zero, and the current cohort count is {why}."}],
                    [], [{"source_id": o["report_id"], "detail": f"{ad} cohort count {o['count']}"} for o in (p.outcome_reports if p else [])])
        base = ad
    else:
        base = funded[0] if funded else next((p.ad_id for p in cp.pairs if p.eligible), None)
    change, reference = None, None
    m = re.search(r"draft creative question is ‘([^’]+)’", q) or re.search(r"(?:test|experiment) (?:that|which|to) ([^.?]+)[.?]", q) \
        or re.search(r"(?:[Ss]ketch|[Dd]raft|[Dd]esign|[Pp]ropose|[Rr]ecommend) (?:a |an |the )?(?:controlled |two-arm |single |text-only )*([\w -]+?) (?:test|experiment|A/B test)\b", q) \
        or re.search(r"(?:Propose|Recommend|Design) an? ([^.?]*?(?:test|comparison)[^.?]*)[.?]", q)
    origin = "fallback"
    if m:
        change = re.split(r" and (?:tell|say|give|find|calculate|state|explain)\b", m.group(1).strip().rstrip("?"))[0][:140]
        origin = "request-text"
    seg = _best_segment(ds, cp, base) if base else None
    if change is None and seg is not None:
        change = f"open with the {ts(seg['segment_start_ms'])}–{ts(seg['segment_end_ms'])} scene"
        origin = "segment"
        reference = f"{ts(seg['segment_start_ms'])}–{ts(seg['segment_end_ms'])}"
        refs.append({"source_id": seg["segment_report_id"], "detail": f"{seg['cta_clicks']} CTA clicks in {ts(seg['segment_start_ms'])}–{ts(seg['segment_end_ms'])}, the highest click rate per second"})
        recs.append({"ad_variant_id": base, "element": "video opening", "reference": reference,
                     "proposed_change": f"Test a cut that opens with the {reference} scene.", "source_id": seg["segment_report_id"]})
    if change is None:
        change = "one creative element (the single change named in the request)"
    sec = f"{req['secondary_metric'].replace('_', ' ')} stays {req['secondary_operator']} {float(req['secondary_limit_pct']):g}%"
    scope = next((ds.scopes[a.scope_id] for a in cp.plan.allocations if a.ad_id == base), None)
    held = ["audience" + (f" ({scope['region']} {scope['audience'][:50]})" if scope else ""), "placement", "offer", "CTA", "destination",
            "spend per arm", "delivery dates"]
    comp = {"status": "proposed", "comparison_id": None,
            "arms": [f"A: current {base}", f"B: {base} with {change}"] if base else ["A: current creative", f"B: {change}"],
            "varied": [change], "held_fixed": held,
            "decision_rule": f"Randomize the eligible audience between arms. After both arms settle, switch to B only if {metric_phrase(req)} and {sec}; otherwise keep A.",
            "affects_todays_allocation": False}
    feas, frefs = feasibility(gem, ds, cp)
    refs += frefs
    if feas and feas.get("slots"):
        comp.update(feas["chosen"])
        if len(feas["slots"]) > 1:
            comp["slot_options"] = feas["slots"]
    comp["_origin"] = origin
    return [comp], recs, refs
