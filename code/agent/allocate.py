"""Budget allocation.

Divisible mode (default): greedy by objective per historical dollar.
  Constraints are a single budget, one spend cap per placement (scope), and an
  optional cap per (placement, ad) from the active ad limit. Each (placement,
  ad) belongs to exactly one placement, so the caps form a laminar family and
  the feasible set is a polymatroid: filling the most efficient pair first is
  exactly optimal for a linear objective. That is why no optimizer is used here.

Block mode (indivisible signed blocks, "at most one complete block"):
  value is a step function (outcomes rounded down) and blocks are all-or-
  nothing, so greedy by efficiency can pick the wrong block. We enumerate
  feasible subsets (there are only a handful of blocks per case) and take the
  best total projected objective. See `choose_blocks`.

All efficiencies are historical and are only an estimate of what the next
dollar will deliver.
"""
from __future__ import annotations

import itertools
import math
from dataclasses import dataclass, field

from .metrics import PairMetrics


@dataclass
class Allocation:
    ad_id: str
    scope_id: str
    usd: float
    reason: str = ""
    projected: dict | None = None


@dataclass
class Plan:
    allocations: list[Allocation]
    unallocated: float
    blockers: list[str] = field(default_factory=list)  # what stopped the next dollar
    excluded: list[tuple[PairMetrics, str]] = field(default_factory=list)
    ranking: list[PairMetrics] = field(default_factory=list)
    mode: str = "greedy"
    alternatives: list[dict] = field(default_factory=list)


def exclusion_reason(p: PairMetrics) -> str | None:
    if not p.eligible:
        return "audience/placement not eligible"
    if p.scope_cap is not None and p.scope_cap <= 0:
        return "placement spend cap is $0"
    if p.pair_cap is not None and p.pair_cap <= 0:
        return f"ad limit {p.limit['limit_id']} allows $0"
    if p.limit is not None and p.limit.get("remaining_capacity") == 0:
        return f"ad limit {p.limit['limit_id']} has no remaining capacity"
    if p.outcome_status != "confirmed":
        return f"primary outcome {p.outcome_status} at cutoff"
    if not p.outcomes:
        return "no confirmed qualifying outcomes"
    if p.sec_status != "confirmed":
        return f"secondary metric {p.sec_status} at cutoff"
    if not p.meets_limit:
        return "secondary metric misses the limit"
    return None


def greedy(pairs: list[PairMetrics], budget: float, objective: str, extra_excl=None) -> Plan:
    excluded, cands = [], []
    for p in pairs:
        why = exclusion_reason(p) or (extra_excl(p) if extra_excl else None)
        if why is None and objective == "net_value" and (p.efficiency(objective) or 0) <= 0:
            why = "non-positive net value per dollar" if p.net_value is not None else "no value terms for this ad"
        if why:
            excluded.append((p, why))
        else:
            cands.append(p)
    # higher objective per dollar first; ties -> more outcomes, then ids for determinism
    cands.sort(key=lambda p: (-(p.efficiency(objective) or 0), -(p.outcomes or 0), p.scope_id, p.ad_id))
    scope_room: dict[str, float] = {}
    remaining = float(budget)
    allocs, blockers = [], []
    for p in cands:
        room = scope_room.setdefault(p.scope_id, p.scope_cap if p.scope_cap is not None else math.inf)
        caps = {"budget": remaining, "placement cap": room}
        if p.pair_cap is not None:
            caps[f"ad limit {p.limit['limit_id']}"] = p.pair_cap
        amt = math.floor(min(caps.values()) + 1e-9)
        binding = min(caps, key=caps.get)
        if amt <= 0:
            blockers.append(f"{p.ad_id}@{p.scope_id}: nothing left ({binding})")
            continue
        allocs.append(Allocation(p.ad_id, p.scope_id, float(amt), reason=f"stopped by {binding}"))
        scope_room[p.scope_id] = room - amt
        remaining -= amt
        blockers.append(f"{p.ad_id}@{p.scope_id}: ${amt} stopped by {binding}")
    return Plan(allocations=allocs, unallocated=round(remaining, 2), blockers=blockers, excluded=excluded, ranking=cands)


def project_outcomes(p: PairMetrics, price: float) -> int:
    return math.floor(price * p.outcomes / p.spend + 1e-9)


def choose_blocks(pairs: list[PairMetrics], budget: float, objective: str, max_blocks: int = 1, extra_excl=None) -> Plan:
    """Exact search over indivisible blocks priced by the active ad limit."""
    excluded, cands = [], []
    for p in pairs:
        why = exclusion_reason(p) or (extra_excl(p) if extra_excl else None)
        if why is None and p.pair_cap is None:
            why = "no signed block quote"
        if why:
            excluded.append((p, why))
        else:
            cands.append(p)
    scored = []
    for p in cands:
        price = p.pair_cap
        n = project_outcomes(p, price)
        if objective == "net_value":
            if p.value_per_outcome is None:
                excluded.append((p, "no signed contribution terms"))
                continue
            val = n * (p.value_per_outcome - p.incentive) - price
        else:
            val = n
        scored.append((p, price, n, val))
    best, best_val = (), 0.0 if objective == "net_value" else -1
    for k in range(1, max_blocks + 1):
        for combo in itertools.combinations(scored, k):
            if sum(c[1] for c in combo) > budget + 1e-9:
                continue
            if len({c[0].scope_id for c in combo}) < k:
                continue
            v = sum(c[3] for c in combo)
            if v > best_val or (v == best_val and best and sum(c[1] for c in combo) < sum(c[1] for c in best)):
                best, best_val = combo, v
    allocs = [Allocation(c[0].ad_id, c[0].scope_id, float(c[1]), reason="signed indivisible block",
                         projected={"outcomes": c[2], "value": c[3]}) for c in best]
    spent = sum(a.usd for a in allocs)
    alts = [{"ad_id": c[0].ad_id, "scope_id": c[0].scope_id, "price": c[1], "projected_outcomes": c[2], "objective_value": c[3],
             "per_dollar_hist": c[0].efficiency(objective), "fits_budget": c[1] <= budget} for c in scored]
    return Plan(allocations=allocs, unallocated=round(budget - spent, 2), excluded=excluded, ranking=[c[0] for c in scored],
                mode="blocks", alternatives=alts)


def lp_optimal(pairs: list[PairMetrics], budget: float, objective: str, shared: list[dict] | None = None,
               extra_excl=None) -> Plan:
    """Integer-dollar MILP: max sum(eff_i * x_i) s.t. budget, placement caps, ad caps, shared caps.

    Used (a) to verify greedy on every case and (b) as the solver whenever a
    shared cap spans placements, where the cap family may stop being laminar
    and greedy loses its optimality guarantee.
    """
    import numpy as np
    from scipy.optimize import Bounds, LinearConstraint, milp

    base = greedy(pairs, budget, objective, extra_excl)  # reuse exclusions
    cands = base.ranking
    if not cands:
        return base
    n = len(cands)
    c = -np.array([p.efficiency(objective) for p in cands])
    # tiny tie-break toward greedy order to keep solutions deterministic
    c = c - np.linspace(1e-9, 0, n)
    ub = np.array([p.pair_cap if p.pair_cap is not None else budget for p in cands], dtype=float)
    rows, lo, hi = [np.ones(n)], [0], [float(budget)]
    for sid in sorted({p.scope_id for p in cands}):
        cap = next(p.scope_cap for p in cands if p.scope_id == sid)
        if cap is not None:
            rows.append(np.array([1.0 if p.scope_id == sid else 0.0 for p in cands])); lo.append(0); hi.append(cap)
    for sc in shared or []:
        rows.append(np.array([1.0 if p.ad_id in sc["ads"] else 0.0 for p in cands])); lo.append(0); hi.append(sc["cap"])
    res = milp(c, constraints=LinearConstraint(np.vstack(rows), lo, hi), integrality=np.ones(n), bounds=Bounds(0, ub))
    if not res.success:
        return base
    allocs = [Allocation(p.ad_id, p.scope_id, float(round(x))) for p, x in zip(cands, res.x) if round(x) > 0]
    # report binding constraints for "what stopped the next dollar"
    spent = sum(a.usd for a in allocs)
    return Plan(allocations=allocs, unallocated=round(budget - spent, 2), excluded=base.excluded, ranking=cands, mode="milp")


def greedy_shared(pairs, budget, objective, shared, extra_excl=None) -> Plan:
    """Greedy that also respects shared caps (the baseline we compare against MILP)."""
    plan = greedy(pairs, budget, objective, extra_excl)
    if not shared:
        return plan
    remaining = float(budget)
    scope_room, shared_room = {}, [s["cap"] for s in shared]
    allocs, blockers = [], []
    for p in plan.ranking:
        room = scope_room.setdefault(p.scope_id, p.scope_cap if p.scope_cap is not None else math.inf)
        caps = {"budget": remaining, "placement cap": room}
        if p.pair_cap is not None:
            caps[f"ad limit {p.limit['limit_id']}"] = p.pair_cap
        for i, s in enumerate(shared):
            if p.ad_id in s["ads"]:
                caps[f"shared cap {'+'.join(sorted(s['ads']))}"] = shared_room[i]
        amt = math.floor(min(caps.values()) + 1e-9)
        binding = min(caps, key=caps.get)
        if amt <= 0:
            blockers.append(f"{p.ad_id}@{p.scope_id}: nothing left ({binding})")
            continue
        allocs.append(Allocation(p.ad_id, p.scope_id, float(amt), reason=f"stopped by {binding}"))
        scope_room[p.scope_id] = room - amt
        for i, s in enumerate(shared):
            if p.ad_id in s["ads"]:
                shared_room[i] -= amt
        remaining -= amt
        blockers.append(f"{p.ad_id}@{p.scope_id}: ${amt} stopped by {binding}")
    plan.allocations, plan.unallocated, plan.blockers, plan.mode = allocs, round(remaining, 2), blockers, "greedy+shared"
    return plan


def choose_options(opts: dict, budget: float, scope_caps: dict, pair_caps: dict) -> dict:
    """Exhaustive search over fixed booking options (each at most once).

    scope_caps / pair_caps are keyed by region name / (region, ad). Checks budget,
    caps, overlap, optional per-market limit and the plan-wide combined limit.
    Returns the best feasible set plus every evaluated set for the record.
    """
    options = opts["options"]
    evaluated = []
    for k in range(0, len(options) + 1):
        for combo in itertools.combinations(options, k):
            names = [o["name"] for o in combo]
            if any(o.get("overlaps_all") for o in combo) and len(combo) > 1:
                continue
            legs = [l for o in combo for l in o["legs"]]
            spend = sum(l["usd"] for l in legs)
            outcomes = sum(l["outcomes"] for l in legs)
            inst = sum(l.get("installs", 0) for l in legs)
            un = sum(l.get("uninstalls", 0) for l in legs)
            why = []
            if spend > budget + 1e-9:
                why.append("over budget")
            by_region: dict = {}
            for l in legs:
                by_region.setdefault(l["region"], 0)
                by_region[l["region"]] += l["usd"]
                pc = pair_caps.get((l["region"], l["ad"]))
                if pc is not None and l["usd"] > pc + 1e-9:
                    why.append(f"{l['ad']} in {l['region']} over ad cap ${pc:g}")
                if opts.get("market_limit_pct") is not None and l.get("installs"):
                    if 100 * l["uninstalls"] / l["installs"] > opts["market_limit_pct"] + 1e-9:
                        why.append(f"{l['region']} {100*l['uninstalls']/l['installs']:.2f}% over {opts['market_limit_pct']:g}% market cap")
            for reg, s in by_region.items():
                sc = scope_caps.get(reg)
                if sc is not None and s > sc + 1e-9:
                    why.append(f"{reg} over placement cap ${sc:g}")
            rate = 100 * un / inst if inst else None
            if opts.get("plan_limit_pct") is not None and rate is not None and rate > opts["plan_limit_pct"] + 1e-9:
                why.append(f"combined {rate:.2f}% over {opts['plan_limit_pct']:g}%")
            evaluated.append({"options": names, "spend": spend, "outcomes": outcomes, "installs": inst, "uninstalls": un,
                              "combined_rate_pct": None if rate is None else round(rate, 2), "feasible": not why, "why_not": why, "legs": legs})
    feas = [e for e in evaluated if e["feasible"]]
    best = max(feas, key=lambda e: (e["outcomes"], -e["spend"])) if feas else None
    return {"best": best, "evaluated": evaluated}
