"""Deterministic extraction of request terms stated in text.

Covers the phrasings used in the kickoff pack. Anything not matched here is
left to the language-model step (and flagged by the evaluator).
"""
from __future__ import annotations

import re

from .data import Dataset

MONEY = r"\$(\d+(?:,\d{3})*(?:\.\d+)?)"


def _f(x: str) -> float:
    return float(x.replace(",", ""))


def value_terms(ds: Dataset, req: dict) -> dict:
    """Value per qualifying outcome, by ad_id ('*' = all ads)."""
    terms: dict = {}
    if req.get("outcome_value_usd"):
        terms["*"] = float(req["outcome_value_usd"])
    q = req["question"]
    m = re.search(r"signed contribution terms[^.]*?are " + MONEY + r" per qualifying \w+ for (ad_\d+) and " + MONEY + r" for (ad_\d+)", q)
    if m:
        terms[m.group(2)] = _f(m.group(1))
        terms[m.group(4)] = _f(m.group(3))
    for s in ds.scopes_by_case[req["case_id"]]:
        for (sid, ad), _ in list(ds.limits.items()):
            if sid != s["scope_id"]:
                continue
            lim = ds.active_limit(sid, ad, req["as_of"])
            if lim:
                mm = re.search(r"Contribution is " + MONEY + r" per qualifying", lim["reason"])
                if mm:
                    terms[ad] = _f(mm.group(1))
    return terms


def block_mode(ds: Dataset, req: dict) -> int:
    """0 = divisible; n>0 = at most n indivisible blocks."""
    q = req["question"]
    if re.search(r"No partial blocks|full-budget alternatives|Use at most one|at most one complete block", q, re.I):
        return 1
    return 0


def test_terms(req: dict, ds: Dataset) -> dict:
    """Per-arm media minimum, one-time fees, result date, from question and limit notes."""
    q = req["question"]
    out: dict = {}
    m = re.search(r"at least " + MONEY + r" of media per arm", q)
    if m:
        out["per_arm_usd"] = _f(m.group(1))
    m = re.search(r"plus a one-time " + MONEY + r" ?([\w -]*?)(?:fee|charge|setup|cost)?[.,]", q)
    if m:
        out["one_time_usd"] = _f(m.group(1))
    m = re.search(MONEY + r"[ -]per[ -]arm", q)
    if m and "per_arm_usd" not in out:
        out["per_arm_usd"] = _f(m.group(1))
    return out


def shared_caps(req: dict) -> list[dict]:
    """'The shared cap covers ad_X and ad_Y together.' + dated cap values.

    The cap in force is the latest one published and effective on or before the
    cutoff; later ones are reported as future changes.
    """
    q = req["question"]
    m = re.search(r"shared cap covers (ad_\d+) and (ad_\d+) together", q)
    if not m:
        return []
    ads = {m.group(1), m.group(2)}
    dated = [(d, _f(v)) for d, v in re.findall(r"shared cap published and effective on (\d{4}-\d{2}-\d{2}) (?:was|is) " + MONEY, q)]
    live = sorted([x for x in dated if x[0] <= req["as_of"]])
    if not live:
        return []
    return [{"ads": ads, "cap": live[-1][1], "effective_on": live[-1][0], "history": dated}]


def min_outcomes(req: dict) -> int | None:
    m = re.search(r"Require at least (\d+) confirmed outcomes before funding", req["question"])
    return int(m.group(1)) if m else None


def booking_options(req: dict) -> dict | None:
    """Fixed, non-proratable booking options stated in the request (option-set mode).

    Parses the signed-media-plan template: standalone options
    '<name>: spend $S on ad_X in <Region> for N qualifying orders from I installs with U expected uninstall(s)'
    and a bundle '<name>: spend $S1 on <Region> ad_X for N1 qualifying orders and $S2 on <Region> ad_Y for N2.
    The bundle projects U1 uninstall from I1 <Region> installs and U2 from I2 <Region> installs.'
    """
    q = req["question"]
    if "cannot be prorated" not in q:
        return None
    opts = []
    for name, s, ad, region, n, inst, un in re.findall(
            r"([A-Z][\w -]+?): spend " + MONEY + r" on (ad_\d+) in ([\w .–-]+?) for (\d+) qualifying \w+ from (\d+) installs with (\d+) expected uninstall", q):
        opts.append({"name": name.strip(), "legs": [{"ad": ad, "region": region, "usd": _f(s), "outcomes": int(n), "installs": int(inst), "uninstalls": int(un)}]})
    b = re.search(r"([A-Z][\w -]+?): spend " + MONEY + r" on ([\w .–-]+?) (ad_\d+) for (\d+) qualifying \w+ and " + MONEY + r" on ([\w .–-]+?) (ad_\d+) for (\d+)\.", q)
    bp = re.search(r"projects (\d+) uninstalls? from (\d+) ([\w .–-]+?) installs and (\d+) from (\d+) ([\w .–-]+?) installs", q)
    if b and bp:
        legs = [{"ad": b.group(4), "region": b.group(3), "usd": _f(b.group(2)), "outcomes": int(b.group(5))},
                {"ad": b.group(8), "region": b.group(7), "usd": _f(b.group(6)), "outcomes": int(b.group(9))}]
        for leg in legs:
            for un, inst, reg in ((bp.group(1), bp.group(2), bp.group(3)), (bp.group(4), bp.group(5), bp.group(6))):
                if reg.strip() == leg["region"].strip():
                    leg["installs"], leg["uninstalls"] = int(inst), int(un)
        opts.append({"name": b.group(1).strip(), "legs": legs, "overlaps_all": "bundle overlaps both standalone" in q})
    plan_limit = re.search(r"Apply the (\d+(?:\.\d+)?)% secondary limit to the rollout using its combined", q)
    market_cap = re.search(r"(\d+(?:\.\d+)?)% uninstall cap in every funded market", q)
    return {"options": opts, "plan_limit_pct": float(plan_limit.group(1)) if plan_limit else None,
            "market_limit_pct": float(market_cap.group(1)) if market_cap else None}
