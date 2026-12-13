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
    }


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--requests", default=str(HERE.parent / "dataset" / "marketing_requests.csv"))
    ap.add_argument("--dataset", default=str(HERE.parent / "dataset"))
    ap.add_argument("--out", default=str(HERE.parent / "output.csv"))
    ap.add_argument("--traces", default=str(HERE / "traces"))
    ap.add_argument("--run-id", default=time.strftime("run-%Y%m%dT%H%M%SZ", time.gmtime()))
    ap.add_argument("--cases", nargs="*", help="only these case_ids")
    ap.add_argument("--llm", choices=["off", "creative"], default="off", help="enable language-model creative steps")
    args = ap.parse_args(argv)

    ds = Dataset.load(args.dataset)
    reqs = Dataset.requests(args.requests)
    if args.cases:
        reqs = [r for r in reqs if r["case_id"] in set(args.cases)]
    tdir = Path(args.traces) / args.run_id
    tdir.mkdir(parents=True, exist_ok=True)
    rows = []
    for req in reqs:
        cp = plan_case(ds, req)
        extras = {}
        if args.llm != "off":
            from agent.creative_step import creative_extras  # lazy: needs google-genai + key
            extras = creative_extras(ds, cp, tdir)
        rows.append(compose_row(ds, cp, extras))
        (tdir / f"{req['case_id']}.json").write_text(json.dumps(trace_of(cp), indent=1, default=str), encoding="utf-8")
    with open(args.out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=HEADER, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print(f"wrote {len(rows)} rows to {args.out}; traces in {tdir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
