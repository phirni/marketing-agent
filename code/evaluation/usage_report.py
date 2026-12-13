"""Build evaluation/usage_report.md from a run's usage log.

  python evaluation/usage_report.py --run traces/<run_id> [--requests 500]

Every model request made while producing output.csv is in traces/<run_id>/usage.jsonl.
Requests answered from the local cache are logged with the token counts recorded when the
request was originally made (flag "cached"), so totals describe all model work behind the
submitted output, and the live/cached split shows what this particular execution spent.
"""
from __future__ import annotations

import argparse
import json
from collections import defaultdict
from pathlib import Path

# USD per 1M tokens (input, output). Sources noted in the report.
PRICES = {
    "Qwen/Qwen4-35B-A3B": (0.06, 0.36, "Modal Model Library page for Qwen4 35B A3B (shared endpoint), checked 2026-12-13"),
    "gemini-3.8-flash": (0.50, 3.00, "Google AI pricing page, paid tier, checked 2026-12-13 (not used in the final run)"),
}


def main():
    here = Path(__file__).resolve().parent
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", required=True)
    ap.add_argument("--requests", type=int, default=500)
    ap.add_argument("--out", default=str(here / "usage_report.md"))
    a = ap.parse_args()
    run = Path(a.run)
    rows = [json.loads(l) for l in (run / "usage.jsonl").read_text().splitlines() if l.strip()] if (run / "usage.jsonl").exists() else []
    by = defaultdict(lambda: defaultdict(lambda: {"calls": 0, "live": 0, "cached": 0, "in": 0, "out": 0, "think": 0, "lat": []}))
    seen_share = set()
    for r in rows:
        purpose = r.get("purpose", "?")
        if purpose.endswith("(share)"):  # one batched request split across the rule texts it parsed
            purpose = "rule_parse_batch"
            first = r.get("key") not in seen_share
            seen_share.add(r.get("key"))
        else:
            first = True
        b = by[r.get("model", "?")][purpose]
        if first:
            b["calls"] += 1; b["cached" if r.get("cached") else "live"] += 1
        b["in"] += r.get("input_tokens", 0); b["out"] += r.get("output_tokens", 0); b["think"] += r.get("thinking_tokens", 0)
        if not r.get("cached"):
            b["lat"].append(r.get("latency_s", 0))
    n = a.requests
    L = ["# Token usage and cost report", "",
         f"Run: `{run.name}` (the run that wrote the submitted `output.csv`). Requests in the run: **{n}**.", "",
         "Allocation, metrics, limits, budgets and the evaluator are deterministic Python and use no model.",
         "The model is used only for (1) parsing placement-rule text into typed checks, (2) observing creatives",
         "(timestamped frames from the played window, or the image), (3) extracting test-slot terms, and (4) writing creative",
         "recommendations / missing test designs for requests that ask for them (validated in Python).", ""]
    tot = {"calls": 0, "in": 0, "out": 0, "cost": 0.0}
    L += ["## Per model", "", "| provider | model | purpose | requests (live / from cache) | input tokens | output tokens | est. cost USD |", "|---|---|---|---|---|---|---|"]
    for model, purposes in sorted(by.items()):
        pin, pout, _ = PRICES.get(model, (0, 0, "unknown"))
        prov = "Modal (shared endpoint)" if "/" in model else "Google"
        m_in = m_out = m_calls = 0
        for purpose, b in sorted(purposes.items()):
            cost = b["in"] * pin / 1e6 + (b["out"] + b["think"]) * pout / 1e6
            L.append(f"| {prov} | `{model}` | {purpose} | {b['calls']} ({b['live']} / {b['cached']}) | {round(b['in']):,} | {round(b['out'] + b['think']):,} | {cost:.4f} |")
            m_in += b["in"]; m_out += b["out"] + b["think"]; m_calls += b["calls"]
        mcost = m_in * pin / 1e6 + m_out * pout / 1e6
        L.append(f"| **{prov}** | **`{model}` total** | | **{m_calls}** | **{round(m_in):,}** | **{round(m_out):,}** | **{mcost:.4f}** |")
        tot["calls"] += m_calls; tot["in"] += m_in; tot["out"] += m_out; tot["cost"] += mcost
    tt = tot["in"] + tot["out"]
    L += ["", "## Overall", "",
          f"- Model requests: **{tot['calls']}**",
          f"- Input tokens: **{round(tot['in']):,}** · Output tokens: **{round(tot['out']):,}** · Total tokens: **{round(tt):,}**",
          f"- Average tokens per request in the run ({n} requests): **{tt / n:,.1f}**",
          f"- Estimated total cost: **${tot['cost']:.4f}** · per request: **${tot['cost'] / n:.6f}**", "",
          "Most of the 500 requests need no model call: only cases whose placement carries a creative rule, or that",
          "price a test, trigger one. Calls are batched (all rule texts in a few requests; one observation per creative",
          "and played window), and every response is cached, so a rerun of the same inputs makes no new requests.", "",
          "## Latency (live requests)", ""]
    for model, purposes in sorted(by.items()):
        lat = sorted(x for b in purposes.values() for x in b["lat"])
        if lat:
            L.append(f"- `{model}`: {len(lat)} live requests, median {lat[len(lat)//2]:.2f} s, max {lat[-1]:.2f} s")
    L += ["", "## Prices used", ""] + [f"- `{m}`: ${p[0]}/1M input, ${p[1]}/1M output — {p[2]}" for m, p in PRICES.items()]
    L += ["", "Local tools with no API cost: ffmpeg (frames, audio level), faster-whisper `base` on CPU (speech evidence).", ""]
    Path(a.out).write_text("\n".join(L), encoding="utf-8")
    print(f"wrote {a.out}: {tot['calls']} requests, {tt:,} tokens, ${tot['cost']:.4f}")


if __name__ == "__main__":
    main()
