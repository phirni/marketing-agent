"""Version B of test proposals: exact control/treatment, trust check first, Python feasibility.

Order of questions (borrowed from experiment-health practice):
  1. Can we trust the completed comparison?  Python decides: assignment clean? isolated change or a
     full-version comparison (different CTA, played window, edition/destination, several copy edits)?
  2. What exact thing should the buyer change?  Template proposals that already name a concrete,
     evidence-derived change (a video segment) are kept; placeholders and copied peer lines go to Qwen,
     which returns control, treatment, the one changed element, what stays fixed, success rule,
     guardrail and citations as separate fields.
  3. Can the buyer run it?  Python computes cost, balance, shortfall, earliest start, readout and the
     slot choice from the request and signed notes (agent/tests_design.feasibility).
Every proposal records `generated_by` so the experiment can trace which path produced it.
"""
from __future__ import annotations

import re

from .creative_answers import case_brief
from .data import Dataset
from .planner import CasePlan

SYSTEM = """You design one follow-up A/B test for a marketing buyer, or explain why none is needed, using ONLY the brief.
Rules:
- First read the TRUST CHECK. Never credit a single element when the comparison is a full-version comparison or its
  assignment is contaminated; say what it does support (a whole-version difference, or nothing).
- The treatment must be one exact, runnable change a buyer could brief: quote the new line of copy, name the new CTA label,
  or describe the exact visual edit (which scene, what moves where). The control is the current rollout-ready ad as it runs.
- Keep every element the request says to hold fixed; change only one element.
- Do not change the offer's terms (eligibility, number of lines, price, quantity); a copy change may ask people to check them.
- Do not borrow a peer's offer, discount, price or third-party claim the client does not make; borrow a format or framing.
- success_rule: the primary-metric result that would justify switching. guardrail: the secondary limit that must hold.
- test_needed: 'yes' if the request asks for a test or comparison; 'optional' if it asks for an idea or a decision and a test
  would only help later; 'no' if it asks only about funding. If 'no', leave control/treatment empty.
- The control is the rollout-ready ad exactly as it runs now. The treatment is THAT SAME ad with one change; do not swap in a
  different existing ad unless the request asks to compare existing ads.
- If the request names what to test (e.g. an audience message, opening copy, a booking cue, a size cue, a product crop),
  the changed element must be exactly that.
- decision_today: at most two sentences; do not restate allocation amounts (Python reports them). What the buyer should do today. If the brief has a completed comparison of the change the request asks
  about, decision_today must say what that existing report supports on the primary metric and what is still unsettled
  (e.g. a pending guardrail as the condition for reconsidering). Keep that separate from any new test; a new test must not
  simply repeat the completed comparison.
- FEASIBILITY is computed in Python. Restate it faithfully: if it says the test is not runnable today, say so in
  decision_today and name the blocker; never claim a slot fits when Python says it does not.
- If a REFERENCE EXTRACT is named, use that delivery's ad as the peer source and cite its delivery id.
- Cite source ids from the brief for each claim."""

SCHEMA = {"type": "object", "properties": {
    "test_needed": {"type": "string", "enum": ["yes", "optional", "no"]},
    "decision_today": {"type": "string"},
    "what_comparison_supports": {"type": "string"},
    "control": {"type": "string"}, "treatment": {"type": "string"}, "changed_element": {"type": "string"},
    "held_fixed": {"type": "array", "items": {"type": "string"}},
    "success_rule": {"type": "string"}, "guardrail": {"type": "string"},
    "citations": {"type": "array", "items": {"type": "object", "properties": {
        "source_id": {"type": "string"}, "supports": {"type": "string"}}, "required": ["source_id", "supports"]}}},
    "required": ["test_needed", "decision_today", "what_comparison_supports", "control", "treatment", "changed_element",
                 "held_fixed", "success_rule", "guardrail", "citations"]}


def comparison_scope(ds: Dataset, rows: list[dict]) -> tuple[str, list[str]]:
    """'isolated' when the arms differ in one copy line only; otherwise 'full_version' with reasons."""
    why = []
    text = " ".join(r["changed_element"] for r in rows)
    if re.search(r"CTA difference", text, re.I):
        why.append("the arms also differ in CTA")
    if re.search(r"edition and destination|different advertised", text, re.I):
        why.append("the arms advertise a different edition and destination")
    if re.search(r"playback window|changed the presentation", text, re.I):
        why.append("the arms show different presentations / played windows")
    ads = {}
    for r in rows:
        ads.setdefault(r["arm_id"], ds.deliveries[r["delivery_id"]]["ad_id"])
    a = [ds.ads[x] for x in ads.values()]
    if len(a) == 2:
        if (a[0]["cta"] or "") != (a[1]["cta"] or "") and "CTA" not in " ".join(why):
            why.append(f"CTA {a[0]['cta']!r} vs {a[1]['cta']!r}")
        if a[0]["media_path"] != a[1]["media_path"] and a[0]["media_path"] and a[1]["media_path"]:
            why.append("different media assets")
    return ("full_version" if why else "isolated"), why


def trust_lines(ds: Dataset, cp: CasePlan) -> tuple[list[str], dict]:
    from .compose import assignment_status
    out, info = [], {}
    for cid, rows in sorted(cp.ab_tests.items()):
        clean, why_a = assignment_status(rows)
        scope, why_s = comparison_scope(ds, rows)
        info[cid] = {"assignment_clean": clean, "scope": scope}
        out.append(f"- {cid}: assignment {'clean' if clean else 'NOT clean'} ({why_a}); scope {scope}"
                   + (f" ({'; '.join(why_s)})" if why_s else " (one copy line differs)"))
    return out, info


def is_vague(comp: dict) -> bool:
    """Template proposals are concrete only when built from a video segment; everything else is re-designed."""
    return comp.get("_origin") not in ("segment",)


STOP = {"test", "that", "this", "with", "what", "could", "would", "should", "does", "they", "them", "earlier", "next", "flight",
        "clean", "clear", "clearer", "help", "helps", "people", "single", "creative", "edit", "change", "useful", "follow"}


CLAIMS = {
    "free returns / return policy": r"free returns?|easy returns?|return(s)? (are|is) free|no[- ]hassle returns?|money[- ]back",
    "free shipping / delivery": r"free (shipping|delivery)|ships free|delivered free",
    "discount / saving": r"\d+\s?% off|\bsave\b|\bdiscount|\bdeal\b|\bsale\b|cheaper|lowest price",
    "guarantee": r"guarantee|warranty|risk[- ]free",
    "availability / stock": r"available (now )?in stores?|in stock|in[- ]store|same[- ]day|ready (today|now)|limited stock",
    "fit / quality claim": r"true to size|perfect fit|fits (exactly|perfectly)|clearest|best[- ]selling|#1|number one",
}


def claim_sources(ds: Dataset, cp: CasePlan) -> str:
    """Text a promise may be grounded in: the client's approved copy for this campaign, the brief, signed notes."""
    camp = cp.req["campaign_id"]
    parts = [a["ad_copy"] or "" for a in ds.ads.values() if a["campaign_id"] == camp and a["ad_source"] == "campaign"]
    b = ds.brief(camp) if hasattr(ds, "brief") else ds.briefs.get(camp, {})
    parts.append((b or {}).get("text", ""))
    for s in ds.scopes_by_case[cp.req["case_id"]]:
        for (sid, ad), lims in ds.limits.items():
            if sid == s["scope_id"]:
                parts += [l["reason"] for l in lims if l["reported_on"] <= cp.req["as_of"]]
    parts.append(cp.req["question"])
    return " ".join(parts).lower()


def ungrounded_claims(new_text: str, control_text: str, sources: str) -> list[str]:
    out = []
    for name, pat in CLAIMS.items():
        for m in re.finditer(pat, new_text, re.I):
            if re.search(pat, control_text, re.I):
                continue  # already in the approved control
            if not re.search(pat, sources, re.I):
                out.append(f"{name}: '{m.group(0)}'")
    return out


def _sentences(t: str) -> list[str]:
    parts = re.split(r"(?<=[.!?])\s+|\s+[—–]\s+|;\s+|\n+", t or "")
    return [re.sub(r"\s+", " ", p).strip(" .!?\"'“”").lower() for p in parts if len(p.strip(" .!?\"'“”")) > 2]


def change_count(new_text: str, control_text: str) -> tuple[int, list[str]]:
    """Number of distinct experimental changes between treatment copy and control copy.

    A rewritten opening (one or more sentences replacing existing text) is one change; every new promise
    (return policy, discount, guarantee, availability, fit claim) is a change of its own; new lines added
    without replacing anything count one each.
    """
    old, new = _sentences(control_text), _sentences(new_text)
    added = [x for x in new if x not in old]
    removed = [x for x in old if x not in new]
    claim_units = [a for a in added if any(re.search(p, a, re.I) for p in CLAIMS.values())]
    plain = [a for a in added if a not in claim_units]
    # a promise attached to another message inside one sentence ("order your size, free returns if...") counts twice
    mixed = [a for a in claim_units if re.search(r"\band\b|,|;|\bif\b", a) and len(a.split()) > 6]
    n = len(claim_units) + len(mixed)
    if plain:
        n += 1 if removed else len(plain)
    return n, added


def quoted_copy(text: str) -> str:
    qs = re.findall(r"[\"“]([^\"”]{12,})[\"”]", text or "")
    return max(qs, key=len) if qs else ""


def named_subject(template_comps: list[dict]) -> list[str]:
    """Keywords of the thing the request names to test (from the template's request-text parse)."""
    for c in template_comps:
        if c.get("_origin") == "request-text" and c.get("varied"):
            words = re.findall(r"[a-z]{4,}", c["varied"][0].lower().replace("-", " "))
            kw = [w for w in words if w not in STOP | {"client", "actually", "comparison", "tests", "whether", "show", "shows", "which"}]
            return kw[:3]
    return []


UNSUPPORTED = re.compile(r"\d+\s?% off|\boff select\b|\bdiscount\b|\bfree shipping\b|\btested\b|\bclearest\b|\bbest\b", re.I)


def reference_lines(ds: Dataset, cp: CasePlan, facts: dict) -> list[str]:
    from .tests_design import peer_reference
    peer = peer_reference(ds, cp)
    if not peer:
        return []
    d, ad = peer["delivery"], peer["ad"]
    facts["sources"].update({d["delivery_id"], ad.get("ad_id")} | {r["source_id"] for r in peer["refs"]})
    facts["texts"] += [ad.get("ad_copy") or "", ad.get("brand") or ""]
    facts["reference"] = d["delivery_id"]
    L = [f"REFERENCE EXTRACT named in the request: {d['delivery_id']} ({ad.get('brand')}, {ad.get('ad_source')} ad {ad.get('ad_id')}): "
         f"copy “{ad.get('ad_copy')}”; CTA “{ad.get('cta')}”; {d['clicks']} clicks / {d['impressions']} impressions."]
    L += [f"  {r['source_id']}: {r['detail']}" for r in peer["refs"] if r["source_id"].startswith("outcome-report")]
    L.append("  Benchmark usable: " + ("yes" if peer["usable"] else "no — " + "; ".join(peer["why"])))
    return L


def violations(res: dict, req: dict, ds: Dataset, cp: CasePlan, facts: dict, feas_ok, subject=None, analyzed=None) -> list[str]:
    """Python checks of the structured answer against the request's fixed elements and Python's feasibility."""
    from evaluation.requirements_audit import needs_test
    v = []
    q = req["question"]
    if needs_test(q) and res.get("test_needed") == "no":
        v.append("The request asks for a test or comparison; test_needed cannot be 'no'. Design it (and say if it cannot run today).")
    funded = [a.ad_id for a in cp.plan.allocations]
    ctas = {ds.ads[a]["cta"] for a in funded if ds.ads[a]["cta"]}
    keep_cta = re.search(r"\bCTA\b[^.]*fixed|fixed[^.]*\bCTA\b|keep[^.]*\bCTA\b|Preserve the [^.]*CTA", q, re.I)
    blob = " ".join([res.get("treatment", ""), res.get("changed_element", "")])
    if keep_cta and re.search(r"\bCTA\b|button", res.get("changed_element", ""), re.I):
        v.append(f"The request keeps the CTA fixed (currently {', '.join(sorted(ctas)) or 'as served'}); change a different single element.")
    elif keep_cta and ctas and re.search(r"CTA (?:changed|to|from)|button (?:changed|to|from)", blob, re.I):
        v.append(f"The treatment changes the CTA, which the request keeps fixed ({', '.join(sorted(ctas))}).")
    if facts.get("reference") and not any(c.get("source_id") == facts["reference"] for c in res.get("citations", [])):
        v.append(f"Use the named reference extract {facts['reference']} as the peer source and cite it.")
    ctrl, trt = res.get("control", ""), res.get("treatment", "")
    ids_c, ids_t = set(re.findall(r"ad_\d+", ctrl)), set(re.findall(r"ad_\d+", trt))
    asks_ads = re.search(r"compare (the )?(two|both) (ads|existing|delivered)", q, re.I)
    if res.get("test_needed") != "no" and ids_t and ids_c and not (ids_t & ids_c) and not asks_ads:
        v.append(f"The treatment swaps in a different ad ({', '.join(sorted(ids_t))}); keep the control ad ({', '.join(sorted(ids_c))}) and change one element of it.")
    if re.search(r"\b(replaced|revised|rewritten|edited|changed)\b", ctrl, re.I):
        v.append("The control must be the current ad exactly as it runs, with no edits.")
    if subject and res.get("test_needed") != "no":
        blob2 = (res.get("changed_element", "") + " " + trt).lower()
        if not any(k[:5] in blob2 for k in subject):
            v.append(f"The request names what to test ({' '.join(subject)}); the changed element must be that.")
    if analyzed and res.get("test_needed") != "no":
        for c in analyzed:
            for r in ds.ab_by_id.get(c["comparison_id"], []):
                copy = (ds.ads[ds.deliveries[r["delivery_id"]]["ad_id"]]["ad_copy"] or "").split("\n")[0].strip().lower()
                if copy and len(copy) > 20 and copy in trt.lower() and "pending" in c.get("finding", "") and r["arm_id"] != "arm_01":
                    v.append("The new test repeats the completed comparison's treatment. Keep the decision on the existing report in decision_today; "
                             "if the open question is only the pending guardrail, set test_needed to 'optional' and propose a different single change, or none.")
                    break
    client_copy = " ".join(ds.ads[a]["ad_copy"] or "" for a in facts["ads"]).lower()
    evidence = (client_copy + " " + " ".join(facts["texts"])).lower()
    for m in re.finditer(r"\$\s?\d[\d,]*(?:\.\d+)?|\d[\d,]*(?:\.\d+)?\s?%", trt):
        num = re.sub(r"[^\d.]", "", m.group(0))
        if num and num not in re.sub(r"[^\d. ]", " ", evidence.replace(",", "")).split():
            v.append(f"The treatment states a number ('{m.group(0)}') that is not in the client's copy or the observed creative.")
        elif re.search(r"\bsave\b|\boff\b|discount", trt[max(0, m.start() - 20):m.end() + 20], re.I) and "save" not in client_copy and " off" not in client_copy:
            v.append(f"The treatment turns '{m.group(0)}' into a saving or discount claim the client does not make.")
    if cp.plan.allocations and re.search(r"no (test or )?rollout can run|rollout (cannot|can't|is not) (run|funded)|rollouts? (are|is) (also )?underfunded", res.get("decision_today", ""), re.I):
        v.append("The rollout allocation is fixed and funded; only the test's feasibility is in question. Do not say the rollout cannot run.")
    failed = {k[0] for k, c in cp.creative.items() if c.status == "verified_fail"}
    if not cp.plan.allocations and (ids_c & failed) and not re.search(r"cleared|compliant|once .* exists|approved version", ctrl, re.I):
        v.append(f"No supplied ad clears the placement ({', '.join(sorted(ids_c & failed))} fails it). Describe the control as a cleared version that must exist before the test runs.")
    # grounding of promises and the one-change rule (compare with the actual control ad's copy)
    funded = [a.ad_id for a in cp.plan.allocations] or sorted(ids_c)
    ctrl_ad = next(iter(sorted(ids_c & set(funded))), None) or (funded[0] if funded else None)
    ctrl_copy = ds.ads[ctrl_ad]["ad_copy"] if ctrl_ad in ds.ads else quoted_copy(ctrl)
    new_copy = quoted_copy(trt) or trt
    src = claim_sources(ds, cp)
    for c in ungrounded_claims(new_copy, ctrl_copy or "", src):
        v.append(f"The treatment promises something with no source in the client's approved copy, brief or signed terms ({c}). "
                 "Remove it or use only a framing; a peer's offer is inspiration for framing only.")
    passed_cues = [x.check["target"] for k, c in cp.creative.items() if k[0] == ctrl_ad for x in c.checks
                   if x.result == "pass" and x.check["kind"] in ("onscreen_text_present", "visual_present", "text_anywhere")]
    for cue in passed_cues:
        words = [w for w in re.findall(r"[a-z]{4,}", cue.lower()) if w not in STOP][:3]
        near = re.search(r"\b(remove|removes|removing|replace|replaces|drop|delete|swap out|without)\b(\W+\w+){0,4}\W+(" +
                         "|".join(map(re.escape, words)) + r")", trt, re.I) if words else None
        if near and not re.search(r"(first|second|opening|last) (sentence|line)", near.group(0), re.I):
            v.append(f"The treatment removes or replaces '{cue}', which the placement rule requires; keep approved cues and change something else.")
            break
    if res.get("test_needed") != "no" and quoted_copy(trt) and ctrl_copy:
        n, added = change_count(new_copy, ctrl_copy)
        if n > 1:
            v.append(f"The treatment makes {n} copy changes versus the control ({'; '.join(added[:3])}). Make exactly one change.")
    for m in UNSUPPORTED.finditer(trt):
        if m.group(0).lower() not in client_copy:
            v.append(f"The treatment uses a claim or offer the client does not make ('{m.group(0)}'); borrow a format or framing instead.")
    text = " ".join([res.get("decision_today", ""), res.get("success_rule", "")]).lower()
    if feas_ok is False and not re.search(r"cannot|can't|not runnable|short|does not fit|doesn't fit|insufficient|not enough|misses|blocked|too late", text):
        v.append("Python found that no slot fits; decision_today must say the test cannot run today and name the blocker.")
    if feas_ok is True and re.search(r"cannot run|not runnable|does not fit|doesn't fit|insufficient budget", text):
        v.append("Python found a feasible slot; do not say the test cannot run.")
    return v


def limitation_reason(hard: list[str]) -> str:
    kinds = []
    if any(re.search(r"promises something|states a number|saving or discount|claim or offer", h) for h in hard):
        kinds.append("each candidate copy introduced a figure, offer or claim with no source in the client's approved copy, brief or signed terms")
    if any("copy changes versus" in h for h in hard):
        kinds.append("the candidates changed more than one element")
    if any(re.search(r"removes or replaces|keeps the CTA fixed|changes the CTA|swaps in a different ad", h) for h in hard):
        kinds.append("the candidates changed an element the request or placement keeps fixed")
    return "; ".join(kinds) or "no candidate passed the evidence checks"


def mark_unspecified(comp: dict, cp: CasePlan, reason: str, res: dict | None) -> None:
    """State plainly that the treatment is not specified, instead of publishing a vague or unsupported one."""
    funded = [a.ad_id for a in cp.plan.allocations]
    base = funded[0] if funded else "the rollout-ready ad"
    what = (comp.get("varied") or ["the element the request names"])[0]
    what = re.sub(r"^(an? |the )?(comparison|test|experiment)( that| which)? (tests|checks)( whether)?\s*", "", what, flags=re.I)
    what = re.sub(r"^whether\s+", "", what, flags=re.I) or "the element the request names"
    comp["arms"] = [f"Control: {base} as it currently runs",
                    f"Treatment: not specified — {base} with one change to: {what}"]
    comp["treatment_status"] = "unspecified"
    comp["limitation"] = f"No specific treatment is proposed because {reason}."
    comp["next_step"] = ("Write the treatment from client-approved material (an approved example, figure or line) and keep every other "
                         "element of the control unchanged; then run the comparison as framed here.")


def refine(gem, ds: Dataset, cp: CasePlan, comps: list[dict]) -> tuple[list[dict], dict]:
    """Replace vague template proposals with a structured Qwen design; returns (comps, trace)."""
    from evaluation.requirements_audit import needs_test
    from .tests_design import feasibility, feasibility_summary, peer_reference
    proposed = [c for c in comps if c.get("status") == "proposed"]
    trace = {"template": [{k: v for k, v in c.items() if not k.startswith("_")} for c in proposed]}
    keep = [c for c in comps if c.get("status") != "proposed"]
    vague = [c for c in proposed if is_vague(c)]
    concrete = [c for c in proposed if not is_vague(c)]
    asks = needs_test(cp.req["question"]) or bool(peer_reference(ds, cp))
    if not vague and (concrete or not asks):
        for c in proposed:
            c["generated_by"] = "template (concrete)"
        trace["path"] = "template" if proposed else "none (no test requested)"
        return keep + proposed, trace
    from .compose import ab_findings
    analyzed, _ = ab_findings(ds, cp)
    brief, facts = case_brief(ds, cp, analyzed)
    tl, info = trust_lines(ds, cp)
    feas, _ = feasibility(gem, ds, cp)
    fsum = feasibility_summary(feas)
    feas_ok = feas.get("any_feasible") if feas and feas.get("slots") else None
    ref = reference_lines(ds, cp, facts)
    text = brief + ("\n\nTRUST CHECK (computed in Python):\n" + "\n".join(tl) if tl else "\n\nTRUST CHECK: no completed comparison in the brief.")
    if ref:
        text += "\n\n" + "\n".join(ref)
    funded = [a.ad_id for a in cp.plan.allocations] or sorted(facts["ads"])[:1]
    fixed = []
    for a in funded[:1]:
        ad = ds.ads[a]
        if re.search(r"CTA", cp.req["question"]):
            fixed.append(f"CTA label {ad['cta']!r}")
        kind = "video" if ad["media_path"].endswith(".mp4") else ("image" if ad["media_path"] else "text")
        allowed = {"video": "the order or timing of a scene inside the played window, one on-screen text line, or the first sentence of the caption",
                   "image": "one headline or on-screen text line, the crop/framing of the product, or the first sentence of the copy",
                   "text": "the first sentence of the copy"}[kind]
        text += f"\n\nCONTROL AD: {a} ({kind}). FIXED BY THE REQUEST: {', '.join(fixed) or 'see request'}. ELEMENTS YOU MAY CHANGE (pick one): {allowed}."
    subject = named_subject(proposed)
    if subject:
        text += f"\nTHE REQUEST NAMES WHAT TO TEST: {' '.join(subject)}."
    text += "\n\nFEASIBILITY (computed in Python): " + (fsum or "no price, slot or date is given; make no cost or timing claim.")
    text += "\n\nDesign the follow-up test (or explain why none is needed)."
    if gem is None:
        for c in proposed:
            if is_vague(c):
                mark_unspecified(c, cp, "no model was available to design it from the evidence", None)
            c["generated_by"] = "template (model unavailable)"
        trace["path"] = "template-fallback"
        return keep + proposed, trace
    res, attempts, viol = None, [], []
    for attempt in range(3):
        prompt = text if not viol else text + "\n\nYOUR PREVIOUS ANSWER BROKE THESE RULES; FIX THEM:\n- " + "\n- ".join(viol)
        key = gem.key_for("treatment-v7", gem.model, SYSTEM, SCHEMA, prompt)
        res = gem.generate_json(key=key, payload={"text": prompt}, system=SYSTEM, schema=SCHEMA, purpose="treatment_design")
        if res is None:
            break
        viol = violations(res, cp.req, ds, cp, facts, feas_ok, subject, analyzed)
        attempts.append({"answer": res, "violations": viol})
        if not viol:
            break
    if res is None:
        for c in proposed:
            if is_vague(c):
                mark_unspecified(c, cp, "the model returned no usable design", None)
            c["generated_by"] = "template (model unavailable)"
        trace["path"] = "template-fallback"
        return keep + proposed, trace
    flags = list(viol)
    cites = [c for c in res.get("citations", []) if c.get("source_id") in facts["sources"]]
    if len(cites) < len(res.get("citations", [])):
        flags.append("dropped citations not in the brief")
    trace.update({"path": "qwen-structured", "attempts": attempts, "flags": flags, "trust": info, "feasibility": fsum})
    hard = [f for f in flags if re.search(r"promises something|states a number|saving or discount|claim or offer|copy changes versus|removes or replaces|swaps in a different ad|keeps the CTA fixed|changes the CTA", f)]
    if hard:  # still breaks a hard rule after retries: publish the design frame, not an unsupported treatment
        reason = limitation_reason(hard)
        for c in proposed:
            mark_unspecified(c, cp, reason, res)
            c["generated_by"] = "template (qwen design rejected by validator)"
        trace["path"] = "template-after-rejection"
        trace["rejected"] = hard
        return keep + proposed, trace
    if res["test_needed"] == "no" or not res.get("treatment"):
        trace["decision_today"] = res.get("decision_today")
        return keep + concrete, trace
    alloc = "; ".join(f"{a.ad_id} in {a.scope_id} ${a.usd:g}" for a in cp.plan.allocations) or "nothing funded"
    decision = f"Today's allocation (fixed): {alloc}; ${cp.plan.unallocated:g} unallocated. " + res["decision_today"]
    if feas_ok is False and fsum and not re.search(r"cannot|can't|not runnable|short|does not fit|doesn't fit|insufficient|not enough|misses|blocked|too late", res["decision_today"], re.I):
        decision = decision.rstrip(".") + ". " + fsum  # Python's feasibility result is authoritative
    comp = {"status": "proposed", "comparison_id": None,
            "arms": [f"Control: {res['control']}", f"Treatment: {res['treatment']}"],
            "varied": [res["changed_element"]], "held_fixed": res["held_fixed"],
            "decision_rule": f"{res['success_rule']} Guardrail: {res['guardrail']}",
            "what_completed_comparison_supports": res["what_comparison_supports"],
            "decision_today": decision, "test_needed": res["test_needed"],
            "citations": cites, "affects_todays_allocation": False, "generated_by": "qwen-structured"}
    if flags:
        comp["validation_flags"] = flags
    if feas and feas.get("slots"):
        comp.update(feas["chosen"])
        comp["runnable_today"] = bool(feas.get("any_feasible"))
        comp["feasibility"] = fsum
        if len(feas["slots"]) > 1:
            comp["slot_options"] = feas["slots"]
    return keep + [comp], trace
