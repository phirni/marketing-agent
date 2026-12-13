"""Campaign allocation agent: python main.py --requests ../dataset/marketing_requests.csv --out ../output.csv

Writes output.csv (exact contract header) and one JSON trace per case under
traces/<run_id>/ recording the evidence retrieved, every candidate with its
exclusion reason, the allocation mode, and what stopped the next dollar.
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
import time
from dataclasses import asdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from agent.compose import compose_row  # noqa: E402
from agent.data import Dataset  # noqa: E402
from agent.planner import plan_case  # noqa: E402
from agent.tests_design import propose  # noqa: E402

HEADER = ["case_id", "allocations_json", "unallocated_budget_usd", "decision_metrics_json",
          "creative_recommendations_json", "comparisons_json", "evidence_refs_json", "rationale"]


def trace_of(cp) -> dict:
    return {
        "case_id": cp.req["case_id"], "request": cp.req, "mode": cp.mode,
        "value_terms": cp.value_terms, "shared_caps": [{**s, "ads": sorted(s["ads"])} for s in cp.shared],
        "min_outcomes": cp.min_outcomes, "booking_options": cp.options, "greedy_check": cp.greedy_check,
        "candidates": [{"ad_id": p.ad_id, "scope_id": p.scope_id, "eligible": p.eligible, "scope_cap": p.scope_cap,
                        "limit_id": p.limit["limit_id"] if p.limit else None, "pair_cap": p.pair_cap,
                        "deliveries": [d["delivery_id"] for d in p.deliveries], "spend": p.spend,
                        "outcome_reports": [o["report_id"] for o in p.outcome_reports], "outcomes": p.outcomes,
                        "outcome_status": p.outcome_status, "secondary_reports": [s["report_id"] for s in p.secondary_reports],
                        "sec": [p.sec_num, p.sec_den], "sec_status": p.sec_status, "meets_limit": p.meets_limit,
                        "efficiency": p.efficiency(cp.req["objective"]), "notes": p.notes} for p in cp.pairs],
        "excluded": [{"ad_id": p.ad_id, "scope_id": p.scope_id, "why": why} for p, why in cp.plan.excluded],
        "allocations": [asdict(a) for a in cp.plan.allocations], "unallocated": cp.plan.unallocated,
        "blockers": cp.plan.blockers, "alternatives": cp.plan.alternatives,
        "ab_tests": sorted(cp.ab_tests),
        "creative": {f"{k[0]}@{k[1]}": {"status": c.status, "window": c.window,
                                         "checks": [{"source": x.rule_source, "rule": x.rule_text, "check": x.check, "result": x.result,
                                                     "evidence": x.evidence, "method": x.method} for x in c.checks]}
                     for k, c in cp.creative.items()},
        "ambiguity": cp.ambiguity,
        "notes": cp.notes,
    }


def reconcile_recs(recs, comps):
    """Drop recommendations that contradict the published test design (e.g. calling an element the one to test or
    isolate while the proposed comparison holds that element fixed)."""
    import re
    fixed = " ".join(h.lower() for c in comps if c.get("status") == "proposed" for h in c.get("held_fixed", []))
    if not fixed:
        return recs, []
    keep, dropped = [], []
    for r in recs:
        text = (r.get("proposed_change") or "") + " " + (r.get("support_note") or "")
        el = re.findall(r"[a-z]{3,}", (r.get("element") or "").lower().replace("_", " "))
        el = [w for w in el if w not in {"the", "and", "copy", "line", "text", "onscreen"}]
        if re.search(r"isolat|follow-up test|should be tested|can be tested|test (it|this) next|element to test", text, re.I) \
                and el and any(w in fixed for w in el):
            dropped.append({"element": r.get("element"), "proposed_change": r.get("proposed_change")})
            continue
        keep.append(r)
    return keep, dropped


def fill_creative_answers(gem, ds, cp, comps, recs):
    """Answer genuine omissions only: the request asks for creative recommendations / a test and none was produced."""
    from agent.compose import ab_findings
    from agent.creative_answers import answer
    from agent.tests_design import feasibility
    from evaluation.requirements_audit import needs_creative, needs_test
    q = cp.req["question"]
    need_c = needs_creative(q) and not recs
    decided_no_test = any('"treatment"' in n and '"path": "qwen-structured"' in n for n in cp.notes) and \
        not any(c.get("status") == "proposed" for c in comps)
    need_t = needs_test(q) and not any(c.get("status") == "proposed" for c in comps) and not decided_no_test
    if not (need_c or need_t):
        return None
    analyzed, _ = ab_findings(ds, cp)
    out = answer(gem, ds, cp, analyzed + comps, need_c, need_t)
    out["comps"] = []
    if out.get("test"):
        t = out["test"]
        comp = {"status": "proposed", "comparison_id": None, "arms": t["arms"], "varied": t["varied"], "held_fixed": t["held_fixed"],
                "decision_rule": t["decision_rule"], "affects_todays_allocation": False}
        feas, _ = feasibility(gem, ds, cp)
        if feas and feas.get("slots"):
            comp.update(feas["chosen"])
        comp["generated_by"] = "qwen-creative-answer"
        out["comps"] = [comp]
    return out


def prepass(ds, reqs, gem) -> None:
    """Batch the model work so a run needs few requests: parse all rule texts, then observe each creative once."""
    from agent import creative_rules as CR
    from agent.allocate import exclusion_reason
    from agent.metrics import case_pairs
    from agent.terms import value_terms
    from agent.gemini import QuotaExhausted
    need = []
    for req in reqs:
        for p in case_pairs(ds, req, value_terms(ds, req)):
            if exclusion_reason(p) is None:
                rt = CR.rule_texts(ds, req, p)
                if rt:
                    need.append((req, p, rt))
    try:
        CR.batch_parse(gem, [t for _, _, rt in need for _, t in rt])
        ad_targets: dict = {}
        for req, p, _ in need:
            for target, kind in CR.model_targets(ds, req, p):
                ad_targets.setdefault(p.ad_id, {})[target] = kind
        if not getattr(gem, "wants_frames", False):
            CR.batch_observe(gem, ds, ad_targets, CR.VIDEO_MODE["default"])
        else:  # frame inputs depend on each placement's played window
            groups: dict = {}
            for req, p, _ in need:
                win = CR.played_window(ds, p)
                for target, kind in CR.model_targets(ds, req, p):
                    groups.setdefault((p.ad_id, win), {})[target] = kind
            CR.batch_observe_windows(gem, ds, groups)
            # required-version rules from the request text: compare the case's candidate ads side by side
            themes: dict = {}
            for req, p, rt in need:
                for src, text in rt:
                    if src != req["case_id"]:
                        continue
                    for c in CR.PARSE_STORE.get(text) or []:
                        if c["kind"] == "theme_match":
                            themes.setdefault((req["case_id"], c["target"]), []).append((p.ad_id, CR.played_window(ds, p)))
            for (cid, target), cands in sorted(themes.items()):
                CR.theme_compare(gem, ds, cid, target, sorted(set(cands), key=lambda x: x[0]))
    except QuotaExhausted as e:
        print(f"prepass stopped: {e}; continuing with cached results only (unverified checks stay 'unknown')")
        gem.offline = True
    except Exception as e:  # noqa: BLE001
        print(f"prepass error {type(e).__name__}: {e}; per-case checks will retry individually")
    print(f"prepass: {len(need)} pairs under creative rules; parsed {len(CR.PARSE_STORE)} rule texts; observed {len(CR.OBS_STORE)} creatives")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--requests", default=str(HERE.parent / "dataset" / "marketing_requests.csv"))
    ap.add_argument("--dataset", default=str(HERE.parent / "dataset"))
    ap.add_argument("--out", default=str(HERE.parent / "output.csv"))
    ap.add_argument("--traces", default=str(HERE / "traces"))
    ap.add_argument("--run-id", default=time.strftime("run-%Y%m%dT%H%M%SZ", time.gmtime()))
    ap.add_argument("--cases", nargs="*", help="only these case_ids")
    ap.add_argument("--creative", choices=["off", "on", "cache-only"], default="on",
                    help="verify creative placement rules with Gemini (on), only from cached observations (cache-only), or skip (off)")
    ap.add_argument("--backend", choices=["modal-api", "gemini", "modal"], default=__import__("os").environ.get("LLM_BACKEND", "modal-api"),
                    help="model backend: Modal shared endpoint (default), Gemini API, or self-hosted Qwen3-Omni on Modal")
    ap.add_argument("--tests", choices=["v1", "v2"], default="v2", help="test proposals: v1 templates (baseline A) or v2 structured treatment (B)")
    ap.add_argument("--model", default=None, help="Gemini model id (default: env GEMINI_MODEL or agent.gemini.DEFAULT_MODEL)")
    args = ap.parse_args(argv)

    ds = Dataset.load(args.dataset)
    all_reqs = Dataset.requests(args.requests)
    reqs = [r for r in all_reqs if r["case_id"] in set(args.cases)] if args.cases else all_reqs
    tdir = Path(args.traces) / args.run_id
    tdir.mkdir(parents=True, exist_ok=True)
    gem = None
    if args.creative != "off":
        if args.backend == "modal-api":
            from agent.modal_api import ModalAPI as Backend
        elif args.backend == "modal":
            from agent.omni_client import ModalOmni as Backend
        else:
            from agent.gemini import Gemini as Backend
        gem = Backend(model=args.model, usage_log=tdir / "usage.jsonl", offline=args.creative == "cache-only")
    if gem is not None:
        prepass(ds, all_reqs, gem)  # always over the full request file, so batched cache keys match a full run
    rows = []
    for i, req in enumerate(reqs):
        try:
            cp = plan_case(ds, req, gem)
            comps, recs, trefs = propose(gem, ds, cp)
            if args.tests == "v2":
                from agent.treatment import refine
                comps, ttrace = refine(gem, ds, cp, comps)
                cp.notes.append(json.dumps({"treatment": ttrace}, default=str))
            ca = fill_creative_answers(gem, ds, cp, comps, recs)
            if ca:
                recs = recs + ca["recs"]
                comps = comps + ca.get("comps", [])
                cp.notes.append(json.dumps({"creative_answer": {k: v for k, v in ca.items() if k != "comps"}}, default=str))
            recs, dropped = reconcile_recs(recs, comps)
            if dropped:
                cp.notes.append(json.dumps({"recs_dropped_conflict_with_test": dropped}))
        except Exception as e:  # noqa: BLE001
            from agent.gemini import QuotaExhausted
            if isinstance(e, QuotaExhausted):
                print(f"STOPPED at {req['case_id']} ({i}/{len(reqs)}): {e}. Cached results are kept; "
                      f"rerun the same command to resume. output.csv was not written.")
                return 2
            raise
        rows.append(compose_row(ds, cp, {"comparisons": comps, "creative_recommendations": recs, "evidence_refs": trefs}))
        (tdir / f"{req['case_id']}.json").write_text(json.dumps(trace_of(cp), indent=1, default=str), encoding="utf-8")
    if gem is not None:
        (tdir / "gemini_stats.json").write_text(json.dumps({"model": gem.model, **gem.stats}, indent=1))
    with open(args.out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=HEADER, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print(f"wrote {len(rows)} rows to {args.out}; traces in {tdir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
