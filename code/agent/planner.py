"""Per-case planning: gather evidence, pick the allocation mode, solve, and record why.

Mode selection:
  options  - the request lists fixed, non-proratable booking options (exhaustive search)
  blocks   - signed indivisible blocks / full-budget alternatives (exhaustive search)
  milp     - divisible spend with a shared cap across ads (MILP; greedy kept for comparison)
  greedy   - divisible spend with placement and ad caps only (greedy is provably optimal)
"""
from __future__ import annotations

from dataclasses import dataclass, field

from . import terms as T
from .allocate import Allocation, Plan, choose_blocks, choose_options, greedy, greedy_shared, lp_optimal
from .data import Dataset
from .metrics import PairMetrics, case_pairs


@dataclass
class CasePlan:
    req: dict
    pairs: list[PairMetrics]
    plan: Plan
    mode: str
    value_terms: dict
    shared: list[dict]
    min_outcomes: int | None
    options: dict | None = None
    greedy_check: dict | None = None
    ab_tests: dict = field(default_factory=dict)
    notes: list[str] = field(default_factory=list)
    creative: dict = field(default_factory=dict)  # (ad_id, scope_id) -> PairCreative
    ambiguity: dict | None = None  # set when unknown creative checks change who gets funded


def plan_case(ds: Dataset, req: dict, gem=None) -> CasePlan:
    budget = float(req["budget_usd"] or 0)
    vt = T.value_terms(ds, req)
    pairs = case_pairs(ds, req, vt)
    creative = {}
    if gem is not None:
        from .allocate import exclusion_reason
        from .creative_rules import check_pair, rule_texts
        parse_cache: dict = {}
        for p in pairs:
            if exclusion_reason(p) is None and rule_texts(ds, req, p):
                try:
                    creative[(p.ad_id, p.scope_id)] = check_pair(gem, ds, req, p, parse_cache)
                except Exception as e:  # noqa: BLE001  never crash a case; an unchecked rule stays unknown
                    from .gemini import QuotaExhausted
                    if isinstance(e, QuotaExhausted):
                        raise
                    from .creative_rules import CreativeCheck, PairCreative
                    pc = PairCreative(p.ad_id, p.scope_id, None)
                    pc.checks.append(CreativeCheck("error", "", {"id": "err", "kind": "error", "target": "creative check", "window": "played"},
                                                   "unknown", f"check failed: {type(e).__name__}: {str(e)[:120]}", "none"))
                    creative[(p.ad_id, p.scope_id)] = pc
    cp = _plan(ds, req, budget, vt, pairs, creative, unknown_as_pass=False)
    cp.creative = creative
    if any(c.status == "unknown" for c in creative.values()):
        alt = _plan(ds, req, budget, vt, pairs, creative, unknown_as_pass=True)
        a1 = sorted((a.ad_id, a.scope_id, a.usd) for a in cp.plan.allocations)
        a2 = sorted((a.ad_id, a.scope_id, a.usd) for a in alt.plan.allocations)
        if a1 != a2:
            cp.ambiguity = {"if_unknown_passed": a2, "as_planned": a1,
                            "unknown_pairs": [f"{k[0]}@{k[1]}" for k, c in creative.items() if c.status == "unknown"]}
    return cp


def _plan(ds, req, budget, vt, pairs, creative, unknown_as_pass) -> CasePlan:
    shared = T.shared_caps(req)
    mino = T.min_outcomes(req)

    def extra(p):
        if mino and (p.outcomes or 0) < mino:
            return f"fewer than {mino} confirmed outcomes"
        c = creative.get((p.ad_id, p.scope_id))
        if c is not None:
            if c.status == "verified_fail":
                return f"creative rule fails: {c.summary()}"
            if c.status == "unknown" and not unknown_as_pass:
                return f"creative rule unverified: {c.summary()}"
        return None
    opts = T.booking_options(req)
    nb = T.block_mode(ds, req)
    deliveries = [d["delivery_id"] for p in pairs for d in p.deliveries]
    ab = ds.ab_tests_for(deliveries, req["as_of"])

    if opts and opts["options"]:
        scopes = ds.scopes_by_case[req["case_id"]]
        scope_caps = {s["region"]: s["max_spend_usd"] for s in scopes if s["eligible"]}
        pair_caps = {}
        for s in scopes:
            for p in pairs:
                if p.scope_id == s["scope_id"] and p.pair_cap is not None:
                    pair_caps[(s["region"], p.ad_id)] = p.pair_cap
        res = choose_options(opts, budget, scope_caps, pair_caps)
        allocs = []
        if res["best"]:
            for leg in res["best"]["legs"]:
                sid = next(s["scope_id"] for s in scopes if s["region"] == leg["region"] and s["eligible"])
                allocs.append(Allocation(leg["ad"], sid, leg["usd"], projected={"outcomes": leg["outcomes"]}))
        spent = sum(a.usd for a in allocs)
        plan = Plan(allocations=allocs, unallocated=round(budget - spent, 2), mode="options", alternatives=res["evaluated"])
        # naive greedy for comparison: best outcomes-per-dollar option first, each option judged on its own rate
        naive = _naive_option_greedy(opts, budget)
        cp = CasePlan(req, pairs, plan, "options", vt, shared, mino, options=opts, ab_tests=ab,
                      greedy_check={"naive_greedy": naive, "optimizer": res["best"]})
        return cp

    if nb:
        plan = choose_blocks(pairs, budget, req["objective"], nb, extra)
        g = greedy(pairs, budget, req["objective"], extra)
        # per-dollar greedy pick among blocks (what a naive ranker would choose)
        affordable = [a for a in plan.alternatives if a["fits_budget"] and a["per_dollar_hist"]]
        naive = max(affordable, key=lambda a: a["per_dollar_hist"]) if affordable else None
        return CasePlan(req, pairs, plan, "blocks", vt, shared, mino, ab_tests=ab,
                        greedy_check={"naive_per_dollar_block": naive, "optimizer": plan.alternatives})

    if shared:
        g = greedy_shared(pairs, budget, req["objective"], shared, extra)
        m = lp_optimal(pairs, budget, req["objective"], shared, extra)
        gv = _objective(g, pairs, req["objective"]); mv = _objective(m, pairs, req["objective"])
        use = m if mv > gv + 1e-6 else g
        return CasePlan(req, pairs, use, "milp" if use is m else "greedy+shared", vt, shared, mino, ab_tests=ab,
                        greedy_check={"greedy_value": gv, "milp_value": mv})

    g = greedy(pairs, budget, req["objective"], extra)
    return CasePlan(req, pairs, g, "greedy", vt, shared, mino, ab_tests=ab)


def _objective(plan: Plan, pairs: list[PairMetrics], objective: str) -> float:
    eff = {(p.ad_id, p.scope_id): p.efficiency(objective) or 0 for p in pairs}
    return sum(a.usd * eff[(a.ad_id, a.scope_id)] for a in plan.allocations)


def _naive_option_greedy(opts: dict, budget: float) -> dict:
    lim = opts.get("plan_limit_pct")
    chosen, spend, used_overlap = [], 0.0, False
    for o in sorted(opts["options"], key=lambda o: -sum(l["outcomes"] for l in o["legs"]) / sum(l["usd"] for l in o["legs"])):
        cost = sum(l["usd"] for l in o["legs"])
        inst = sum(l.get("installs", 0) for l in o["legs"]); un = sum(l.get("uninstalls", 0) for l in o["legs"])
        if lim is not None and inst and 100 * un / inst > lim:
            continue  # naive: judge each option on its own rate
        if spend + cost > budget or (o.get("overlaps_all") and chosen) or (used_overlap):
            continue
        chosen.append(o); spend += cost; used_overlap = used_overlap or bool(o.get("overlaps_all"))
    return {"options": [o["name"] for o in chosen], "spend": spend, "outcomes": sum(l["outcomes"] for o in chosen for l in o["legs"])}
