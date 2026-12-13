"""Compare two runs: which allocations and creative-eligibility decisions changed, and why.

  python evaluation/compare_runs.py --old ../checkpoints/baseline-v0 --new traces/<run_id> --new-csv ../output.csv
Writes a markdown report (default evaluation/run_comparison.md).
"""
from __future__ import annotations

import argparse
import csv
import json
from collections import Counter
from pathlib import Path


def allocs(csv_path: Path) -> dict:
    out = {}
    for r in csv.DictReader(open(csv_path, encoding="utf-8")):
        out[r["case_id"]] = (sorted((a["ad_variant_id"], a["scope"]["scope_id"], float(a["allocation_usd"])) for a in json.loads(r["allocations_json"])),
                             float(r["unallocated_budget_usd"]))
    return out


def main():
    here = Path(__file__).resolve().parent
    ap = argparse.ArgumentParser()
    ap.add_argument("--old", required=True, help="checkpoint dir with output.csv")
    ap.add_argument("--new", required=True, help="trace dir of the new run")
    ap.add_argument("--new-csv", required=True)
    ap.add_argument("--out", default=str(here / "run_comparison.md"))
    a = ap.parse_args()
    old, new = allocs(Path(a.old) / "output.csv"), allocs(Path(a.new_csv))
    traces = {p.stem: json.loads(p.read_text()) for p in Path(a.new).glob("case_*.json")}
    changed, status_count, unresolved = [], Counter(), []
    for cid in sorted(new, key=lambda c: int(c.split("_")[1])):
        t = traces.get(cid, {})
        for k, v in (t.get("creative") or {}).items():
            status_count[v["status"]] += 1
            if v["status"] == "unknown":
                bad = [c for c in v["checks"] if c["result"] == "unknown"]
                unresolved.append((cid, k, "; ".join(f"{c['check']['kind']} '{c['check']['target']}': {c['evidence']}" for c in bad)[:300]))
        if old.get(cid) != new[cid]:
            o, n = old.get(cid, ([], None)), new[cid]
            removed = [x for x in o[0] if x not in n[0]]
            added = [x for x in n[0] if x not in o[0]]
            why = []
            for ad, sid, _ in removed:
                ex = next((e["why"] for e in t.get("excluded", []) if e["ad_id"] == ad and e["scope_id"] == sid), None)
                why.append(f"{ad}@{sid}: {ex or 'reduced (cap/budget now used by another ad)'}")
            changed.append((cid, o, n, removed, added, why, t.get("ambiguity")))
    L = ["# Run comparison", "", f"Old: `{a.old}` · New: `{a.new}`", "",
         f"Cases with changed allocations: **{len(changed)}** of {len(new)}", "",
         "Creative-rule status of the (ad, placement) pairs checked in the new run: " +
         ", ".join(f"{k} {v}" for k, v in sorted(status_count.items())), "",
         "## Changed allocations", "", "| case | old | new | why |", "|---|---|---|---|"]
    fmt = lambda x: "; ".join(f"{ad}@{sid} ${usd:g}" for ad, sid, usd in x[0]) + f" (unalloc ${x[1]:g})" if x[1] is not None else "-"
    for cid, o, n, rem, add, why, amb in changed:
        w = " / ".join(why) + (f" · ambiguity: if unknown passed -> {amb['if_unknown_passed']}" if amb else "")
        L.append(f"| {cid} | {fmt(o)} | {fmt(n)} | {w.replace('|', '/')} |")
    L += ["", "## Unresolved creative checks (unknown -> not funded)", ""]
    L += [f"- {cid} {pair}: {why}" for cid, pair, why in unresolved] or ["- none"]
    amb = [(c, t["ambiguity"]) for c, t in traces.items() if t.get("ambiguity")]
    L += ["", "## Ambiguity that changes who gets funded", ""]
    L += [f"- {c}: planned {x['as_planned']} vs if unknown passed {x['if_unknown_passed']} (unknown: {x['unknown_pairs']})" for c, x in sorted(amb)] or ["- none"]
    Path(a.out).write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"changed {len(changed)}; statuses {dict(status_count)}; unresolved {len(unresolved)}; ambiguous {len(amb)} -> {a.out}")


if __name__ == "__main__":
    main()
