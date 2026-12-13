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
- Do not borrow a peer's offer, discount, price or third-party claim the client does not make; borrow a format or framing.
- success_rule: the primary-metric result that would justify switching. guardrail: the secondary limit that must hold.
- test_needed: 'yes' if the request asks for a test or comparison; 'optional' if it asks for an idea or a decision and a test
  would only help later; 'no' if it asks only about funding. If 'no', leave control/treatment empty.
- decision_today: one sentence on what the buyer should do today (the allocation is fixed; do not change it).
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


UNSUPPORTED = re.compile(r"\d+\s?% off|\boff select\b|\bdiscount\b|\bfree shipping\b|\btested\b|\bclearest\b|\bbest\b", re.I)


def refine(gem, ds: Dataset, cp: CasePlan, comps: list[dict]) -> tuple[list[dict], dict]:
    """Replace vague template proposals with a structured Qwen design; returns (comps, trace)."""
    from .tests_design import feasibility
    proposed = [c for c in comps if c.get("status") == "proposed"]
    trace = {"template": [{k: v for k, v in c.items() if not k.startswith("_")} for c in proposed]}
    keep = [c for c in comps if c.get("status") != "proposed"]
    concrete = [c for c in proposed if not is_vague(c)]
    if proposed and not [c for c in proposed if is_vague(c)]:
        for c in proposed:
            c["generated_by"] = "template (concrete)"
        trace["path"] = "template"
        return keep + proposed, trace
    from .compose import ab_findings
    analyzed, _ = ab_findings(ds, cp)
    brief, facts = case_brief(ds, cp, analyzed)
    tl, info = trust_lines(ds, cp)
    text = brief + ("\n\nTRUST CHECK (computed in Python):\n" + "\n".join(tl) if tl else "\n\nTRUST CHECK: no completed comparison in the brief.")
    text += "\n\nDesign the follow-up test (or explain why none is needed)."
    res = None
    if gem is not None:
        key = gem.key_for("treatment-v1", gem.model, SYSTEM, SCHEMA, text)
        res = gem.generate_json(key=key, payload={"text": text}, system=SYSTEM, schema=SCHEMA, purpose="treatment_design")
    if res is None:
        for c in proposed:
            c["generated_by"] = "template (model unavailable)"
        trace["path"] = "template-fallback"
        return keep + proposed, trace
    flags = []
    cites = [c for c in res.get("citations", []) if c.get("source_id") in facts["sources"]]
    if len(cites) < len(res.get("citations", [])):
        flags.append("dropped citations not in the brief")
    client_copy = " ".join(ds.ads[a]["ad_copy"] or "" for a in facts["ads"]).lower()
    for m in UNSUPPORTED.finditer(res.get("treatment", "")):
        if m.group(0).lower() not in client_copy:
            flags.append(f"treatment uses a claim/offer the client does not make: '{m.group(0)}'")
    trace.update({"path": "qwen-structured", "raw": res, "flags": flags, "trust": info})
    if res["test_needed"] == "no" or not res.get("treatment"):
        trace["decision_today"] = res.get("decision_today")
        return keep + concrete, trace
    comp = {"status": "proposed", "comparison_id": None,
            "arms": [f"Control: {res['control']}", f"Treatment: {res['treatment']}"],
            "varied": [res["changed_element"]], "held_fixed": res["held_fixed"],
            "decision_rule": f"{res['success_rule']} Guardrail: {res['guardrail']}",
            "what_completed_comparison_supports": res["what_comparison_supports"],
            "decision_today": res["decision_today"], "test_needed": res["test_needed"],
            "citations": cites, "affects_todays_allocation": False, "generated_by": "qwen-structured"}
    if flags:
        comp["validation_flags"] = flags
    feas, _ = feasibility(gem, ds, cp)
    if feas and feas.get("slots"):
        comp.update(feas["chosen"])
        if len(feas["slots"]) > 1:
            comp["slot_options"] = feas["slots"]
    return keep + [comp], trace
