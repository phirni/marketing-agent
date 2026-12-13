"""Evidence store: loads the kickoff dataset and answers cutoff-aware queries.

Every query that touches a dated record takes `as_of` and never returns a record
reported after it. Records reported later are still exposed through
`late_reports()` so the agent can explain what is pending, but they are never
used for a metric.
"""
from __future__ import annotations

import csv
import re
import sqlite3
from collections import defaultdict
from dataclasses import dataclass, field
from pathlib import Path

TABLES = {
    "case_scopes": "case_scopes",
    "ad_limits": "ad_limits",
    "ads": "ads",
    "delivery_report": "delivery_report",
    "outcome_reports": "outcome_reports",
    "secondary_reports": "secondary_reports",
    "ab_tests": "ab_tests",
    "video_segment_metrics": "video_segment_metrics",
}


NON_AUTHORITATIVE = re.compile(r"operational dashboard|dashboard placeholder|partial export|placeholder", re.I)


def _rows(db: Path, table: str) -> list[dict]:
    con = sqlite3.connect(db)
    con.row_factory = sqlite3.Row
    try:
        return [dict(r) for r in con.execute(f"select * from {table}")]
    finally:
        con.close()


@dataclass
class Dataset:
    root: Path
    scopes: dict = field(default_factory=dict)
    scopes_by_case: dict = field(default_factory=lambda: defaultdict(list))
    ads: dict = field(default_factory=dict)
    deliveries: dict = field(default_factory=dict)
    deliveries_by_scope: dict = field(default_factory=lambda: defaultdict(list))
    outcomes: dict = field(default_factory=lambda: defaultdict(list))
    secondary: dict = field(default_factory=lambda: defaultdict(list))
    limits: dict = field(default_factory=lambda: defaultdict(list))
    ab_by_delivery: dict = field(default_factory=lambda: defaultdict(list))
    ab_by_id: dict = field(default_factory=lambda: defaultdict(list))
    segments: dict = field(default_factory=lambda: defaultdict(list))
    briefs: dict = field(default_factory=dict)

    @classmethod
    def load(cls, root: str | Path) -> "Dataset":
        root = Path(root)
        ds = cls(root=root)
        for s in _rows(root / "case_scopes.sqlite", "case_scopes"):
            ds.scopes[s["scope_id"]] = s
            if s["case_id"]:
                ds.scopes_by_case[s["case_id"]].append(s)
        for a in _rows(root / "ads.sqlite", "ads"):
            ds.ads[a["ad_id"]] = a
        for d in _rows(root / "delivery_report.sqlite", "delivery_report"):
            ds.deliveries[d["delivery_id"]] = d
            ds.deliveries_by_scope[d["scope_id"]].append(d)
        for o in _rows(root / "outcome_reports.sqlite", "outcome_reports"):
            ds.outcomes[o["delivery_id"]].append(o)
        for s in _rows(root / "secondary_reports.sqlite", "secondary_reports"):
            ds.secondary[s["delivery_id"]].append(s)
        for l in _rows(root / "ad_limits.sqlite", "ad_limits"):
            ds.limits[(l["scope_id"], l["ad_id"])].append(l)
        for t in _rows(root / "ab_tests.sqlite", "ab_tests"):
            ds.ab_by_delivery[t["delivery_id"]].append(t)
            ds.ab_by_id[t["comparison_id"]].append(t)
        for v in _rows(root / "video_segment_metrics.sqlite", "video_segment_metrics"):
            ds.segments[v["delivery_id"]].append(v)
        for p in sorted((root / "campaign_briefs").glob("*.md")):
            text = p.read_text(encoding="utf-8")
            m = re.search(r"campaign_\d+", text)
            if m:
                ds.briefs[m.group(0)] = {"path": str(p.relative_to(root)), "text": text}
        for lst in list(ds.outcomes.values()) + list(ds.secondary.values()):
            lst.sort(key=lambda r: (r["reported_on"], r["report_id"]))
        return ds

    # ---- requests -------------------------------------------------------
    @staticmethod
    def requests(path: str | Path) -> list[dict]:
        with open(path, newline="", encoding="utf-8") as f:
            return list(csv.DictReader(f))

    # ---- cutoff-aware lookups ------------------------------------------
    def outcome_report(self, delivery_id: str, event: str, as_of: str) -> dict | None:
        """Latest authoritative report for this delivery and event visible at the cutoff.

        Reports whose measurement definition marks them as non-decision data
        (operational dashboard exports, placeholders, partial exports) never
        replace a signed count; they are returned only if nothing else exists.
        """
        rows = [r for r in self.outcomes.get(delivery_id, []) if r["event"] == event and r["reported_on"] <= as_of]
        auth = [r for r in rows if not NON_AUTHORITATIVE.search(r["measurement_definition"] or "")]
        rows = auth or rows
        return rows[-1] if rows else None

    def non_authoritative(self, delivery_id: str, event: str, as_of: str) -> list[dict]:
        return [r for r in self.outcomes.get(delivery_id, []) if r["event"] == event and r["reported_on"] <= as_of
                and NON_AUTHORITATIVE.search(r["measurement_definition"] or "")]

    def secondary_report(self, delivery_id: str, metric: str, as_of: str) -> dict | None:
        rows = [r for r in self.secondary.get(delivery_id, []) if r["metric"] == metric and r["reported_on"] <= as_of]
        return rows[-1] if rows else None

    def late_reports(self, delivery_id: str, as_of: str) -> list[dict]:
        return [r for r in self.outcomes.get(delivery_id, []) + self.secondary.get(delivery_id, []) if r["reported_on"] > as_of]

    def active_limit(self, scope_id: str, ad_id: str, as_of: str) -> dict | None:
        """Most recently effective limit for this placement and ad at the cutoff.

        Rule (inferred from samples and limit wording): a limit applies once both
        `effective_on` and `reported_on` are on or before `as_of`; a later
        effective limit supersedes an earlier one ("provisional", "earlier",
        "superseded" wording always carries the earlier date).
        """
        rows = [l for l in self.limits.get((scope_id, ad_id), []) if l["effective_on"] <= as_of and l["reported_on"] <= as_of]
        if not rows:
            return None
        rows.sort(key=lambda l: (l["effective_on"], l["reported_on"], l["limit_id"]))
        return rows[-1]

    def future_limits(self, scope_id: str, ad_id: str, as_of: str) -> list[dict]:
        return [l for l in self.limits.get((scope_id, ad_id), []) if l["effective_on"] > as_of or l["reported_on"] > as_of]

    def segments_for(self, delivery_id: str, as_of: str) -> list[dict]:
        return sorted((s for s in self.segments.get(delivery_id, []) if s["reported_on"] <= as_of), key=lambda s: s["segment_start_ms"])

    def ab_tests_for(self, delivery_ids: list[str], as_of: str) -> dict[str, list[dict]]:
        out: dict[str, list[dict]] = {}
        for d in delivery_ids:
            for t in self.ab_by_delivery.get(d, []):
                if t["reported_on"] <= as_of:
                    out.setdefault(t["comparison_id"], [r for r in self.ab_by_id[t["comparison_id"]] if r["reported_on"] <= as_of])
        return out
