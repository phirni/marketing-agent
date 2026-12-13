"""Pilot of the PRODUCTION creative check (agent.creative_rules) on the labelled pilot set.

Runs the exact agent path (rule parse -> Python checks -> frame observations -> Python rule)
for every (case, ad) rule in pilot_cases.json and compares the pair status with the
ground truth written before any model call. A 'false pass' (expected fail, got pass) is the
dangerous error: it could fund an ineligible placement.

  ../../.venv/bin/python pilot_modal.py [--backend modal-api|gemini] [--out results/pilot_modal]
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
CODE = HERE.parents[1]
sys.path.insert(0, str(CODE))

from agent import creative_rules as CR  # noqa: E402
from agent.data import Dataset  # noqa: E402
from agent.metrics import case_pairs  # noqa: E402
from agent.terms import value_terms  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--backend", default="modal-api")
    ap.add_argument("--out", default=str(HERE / "results" / "pilot_modal"))
    args = ap.parse_args()
    out = Path(args.out); out.mkdir(parents=True, exist_ok=True)
    usage = out / "usage.jsonl"
    if args.backend == "modal-api":
        from agent.modal_api import ModalAPI as B
    else:
        from agent.gemini import Gemini as B
    gem = B(usage_log=usage)
    ds = Dataset.load(CODE.parent / "dataset")
    reqs = {r["case_id"]: r for r in Dataset.requests(CODE.parent / "dataset" / "marketing_requests.csv")}
    pilot = json.loads((HERE / (__import__("os").environ.get("PILOT_FILE", "pilot_cases.json"))).read_text())
    # same batching as main.prepass: parse all rule texts, then one observation per (ad, played window)
    pairs = []
    for item in pilot["items"]:
        for rule in item["rules"]:
            req = reqs[rule["case_id"]]
            pm = next(p for p in case_pairs(ds, req, value_terms(ds, req)) if p.ad_id == item["ad_id"] and p.eligible)
            pairs.append((req, pm))
    CR.batch_parse(gem, [t for req, pm in pairs for _, t in CR.rule_texts(ds, req, pm)])
    if getattr(gem, "wants_frames", False):
        groups = {}
        for req, pm in pairs:
            for target, kind in CR.model_targets(ds, req, pm):
                groups.setdefault((pm.ad_id, CR.played_window(ds, pm)), {})[target] = kind
        CR.batch_observe_windows(gem, ds, groups)
    rows = []
    for item in pilot["items"]:
        for rule in item["rules"]:
            req = reqs[rule["case_id"]]
            pm = next(p for p in case_pairs(ds, req, value_terms(ds, req)) if p.ad_id == item["ad_id"] and p.eligible)
            t0 = time.time()
            pc = CR.check_pair(gem, ds, req, pm, {})
            got = {"verified_pass": "pass", "verified_fail": "fail", "unknown": "unknown", "no_rule": "no_rule"}[pc.status]
            rows.append({"item": item["id"], "case": rule["case_id"], "limit": rule["limit_id"], "active_limit": pm.limit["limit_id"] if pm.limit else None,
                         "type": rule["type"], "expected": rule["expected"], "got": got, "window": pc.window,
                         "seconds": round(time.time() - t0, 1),
                         "checks": [{"kind": c.check["kind"], "target": c.check["target"], "window": c.check.get("window"),
                                     "result": c.result, "method": c.method, "evidence": c.evidence} for c in pc.checks]})
            print(f"{item['id']:12} {rule['case_id']:9} {rule['type']:28} expected={rule['expected']:5} got={got}")
    (out / "results.json").write_text(json.dumps(rows, indent=1, default=str))
    by = defaultdict(lambda: {"n": 0, "correct": 0, "false_pass": 0, "false_fail": 0, "unknown": 0})
    for r in rows:
        for t in (r["type"], "ALL"):
            b = by[t]; b["n"] += 1
            if r["got"] == r["expected"]: b["correct"] += 1
            elif r["got"] == "unknown": b["unknown"] += 1
            elif r["got"] == "pass": b["false_pass"] += 1
            else: b["false_fail"] += 1
    u = [json.loads(l) for l in usage.read_text().splitlines()] if usage.exists() else []
    live = [x for x in u if not x.get("cached")]
    lines = ["# Production-path pilot (" + args.backend + ")", "",
             "| rule type | n | correct | FALSE PASS | false fail | unknown |", "|---|---|---|---|---|---|"]
    for t, b in sorted(by.items(), key=lambda kv: kv[0] == "ALL"):
        lines.append(f"| {t} | {b['n']} | {b['correct']} | {b['false_pass']} | {b['false_fail']} | {b['unknown']} |")
    lines += ["", f"Live model calls: {len(live)}; input tokens {sum(x['input_tokens'] for x in live)}; output tokens {sum(x['output_tokens'] for x in live)}; "
              f"median latency {sorted(x['latency_s'] for x in live)[len(live)//2] if live else 0} s", "", "## Per rule", ""]
    for r in rows:
        lines.append(f"- **{r['item']} / {r['case']}** ({r['type']}, window {r['window']}): expected {r['expected']}, got {r['got']}")
        for c in r["checks"]:
            lines.append(f"  - {c['kind']} '{c['target']}' [{c['window']}] -> {c['result']} via {c['method']}: {c['evidence']}")
    (out / "summary.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines[:12]))


if __name__ == "__main__":
    main()
