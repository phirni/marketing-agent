"""Score a full run's creative verdicts against the 26 labelled (case, ad) rules.

  ../../.venv/bin/python check_run_labels.py ../../traces/<run_id>
Uses the traces of the scored run itself, so it measures exactly what fed output.csv.
"""
import json
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
run = Path(sys.argv[1])
labels = []
for f in ("pilot_cases.json", "heldout_cases.json"):
    for it in json.loads((HERE / f).read_text())["items"]:
        for r in it["rules"]:
            labels.append((it["ad_id"], r["case_id"], r["expected"], f.split("_")[0]))
c, rows = Counter(), []
for ad, case, exp, src in labels:
    t = json.loads((run / f"{case}.json").read_text())
    st = next((v["status"] for k, v in t["creative"].items() if k.startswith(ad + "@")), "not_checked")
    got = {"verified_pass": "pass", "verified_fail": "fail"}.get(st, st)
    funded = any(a["ad_id"] == ad for a in t["allocations"])
    kind = "correct" if got == exp else ("FALSE PASS" if got == "pass" else ("false fail" if got == "fail" else got))
    c[(src, kind)] += 1
    rows.append(f"{src:8} {case:9} {ad:7} expected={exp:5} got={got:12} funded={funded} {kind}")
print("\n".join(rows))
print(dict(c))
