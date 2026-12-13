"""Per-placement metrics computed from the records visible at the cutoff.

Formulas (problem statement + worked samples):
  cost_per_outcome  = delivery spend / qualifying outcome count
  net_value         = outcomes * (value per outcome - incentive per outcome) - spend
  secondary rate    = numerator / denominator * 100   (the report's own cohort)
A metric is `pending` when the latest visible report has a NULL count and a
`settles_on` date, and `unavailable` when there is no usable report or the
denominator is zero. Historical efficiency is an ESTIMATE of what the next
dollar buys; nothing here is a forecast unless status says `projected`.
"""
from __future__ import annotations

from dataclasses import dataclass, field

from .data import Dataset


def r2(x: float | None) -> float | None:
    return None if x is None else round(x + 0.0, 2)


@dataclass
class PairMetrics:
    case_id: str
    scope_id: str
    ad_id: str
    deliveries: list[dict]
    eligible: bool
    scope_cap: float | None
    limit: dict | None
    spend: float
    outcome_reports: list[dict]
    outcomes: int | None
    outcome_status: str  # confirmed | pending | unavailable
    secondary_reports: list[dict]
    sec_num: int | None
    sec_den: int | None
    sec_status: str
    sec_value: float | None
    meets_limit: bool | None
    value_per_outcome: float | None = None
    incentive: float = 0.0
    notes: list[str] = field(default_factory=list)

    @property
    def cpo(self) -> float | None:
        if self.outcome_status != "confirmed" or not self.outcomes:
            return None
        return self.spend / self.outcomes

    @property
    def net_value(self) -> float | None:
        if self.outcome_status != "confirmed" or self.outcomes is None or self.value_per_outcome is None:
            return None
        return self.outcomes * (self.value_per_outcome - self.incentive) - self.spend

    @property
    def pair_cap(self) -> float | None:
        return None if self.limit is None else self.limit["max_spend_usd"]

    def efficiency(self, objective: str) -> float | None:
        """Objective per historical dollar (higher is better)."""
        if self.outcome_status != "confirmed" or not self.spend:
            return None
        if objective == "net_value":
            nv = self.net_value
            return None if nv is None else nv / self.spend
        if not self.outcomes:
            return None
        return self.outcomes / self.spend


def check_limit(value: float, op: str, limit: float) -> bool:
    return {"<=": value <= limit + 1e-9, ">=": value >= limit - 1e-9, "<": value < limit, ">": value > limit}[op]


def pair_metrics(ds: Dataset, req: dict, scope: dict, ad_id: str, value_terms: dict | None = None) -> PairMetrics:
    as_of = req["as_of"]
    dels = [d for d in ds.deliveries_by_scope[scope["scope_id"]] if d["ad_id"] == ad_id]
    ors, srs = [], []
    outcomes, o_status = 0, "confirmed"
    num, den, s_status = 0, 0, "confirmed"
    for d in dels:
        o = ds.outcome_report(d["delivery_id"], req["success_event"], as_of)
        ors.append(o)
        if o is None:
            o_status = "unavailable"
        elif o["count"] is None:
            o_status = "pending" if o_status == "confirmed" else o_status
        else:
            outcomes += o["count"]
        s = ds.secondary_report(d["delivery_id"], req["secondary_metric"], as_of)
        srs.append(s)
        if s is None:
            s_status = "unavailable"
        elif s["numerator"] is None:
            s_status = "pending" if s_status == "confirmed" else s_status
        else:
            num += s["numerator"]
            den += s["denominator"] or 0
    if not dels:
        o_status = s_status = "unavailable"
    sec_value = None
    meets = None
    if s_status == "confirmed":
        if den == 0:
            s_status = "unavailable"
        else:
            sec_value = 100.0 * num / den
            meets = check_limit(round(sec_value, 2), req["secondary_operator"], float(req["secondary_limit_pct"]))
    pm = PairMetrics(
        case_id=req["case_id"], scope_id=scope["scope_id"], ad_id=ad_id, deliveries=dels,
        eligible=bool(scope["eligible"]), scope_cap=scope["max_spend_usd"],
        limit=ds.active_limit(scope["scope_id"], ad_id, as_of),
        spend=sum(d["spend_usd"] for d in dels),
        outcome_reports=[o for o in ors if o], outcomes=outcomes if o_status == "confirmed" else None, outcome_status=o_status,
        secondary_reports=[s for s in srs if s], sec_num=num if s_status == "confirmed" else None,
        sec_den=den if s_status in ("confirmed",) else (srs[-1]["denominator"] if srs and srs[-1] else None),
        sec_status=s_status, sec_value=sec_value, meets_limit=meets,
    )
    if len(dels) > 1:
        pm.notes.append(f"pooled {len(dels)} deliveries")
    if value_terms:
        v = value_terms.get(ad_id, value_terms.get("*"))
        if v is not None:
            pm.value_per_outcome = v
    if req.get("incentive_cost_usd"):
        pm.incentive = float(req["incentive_cost_usd"])
    return pm


def case_pairs(ds: Dataset, req: dict, value_terms: dict | None = None) -> list[PairMetrics]:
    out = []
    for scope in ds.scopes_by_case[req["case_id"]]:
        ad_ids = sorted({d["ad_id"] for d in ds.deliveries_by_scope[scope["scope_id"]]})
        for ad in ad_ids:
            if ds.ads.get(ad, {}).get("ad_source", "campaign") != "campaign":
                continue
            out.append(pair_metrics(ds, req, scope, ad, value_terms))
    return out
