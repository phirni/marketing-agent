"""Generalization checks for test-slot pricing (agent.tests_design.stated_prices / slot_cost).

Run: python -m pytest tests/ -q   (or: python tests/test_test_costs.py)
The inputs are synthetic sentences in the phrasings the requests and signed notes use, with
fee values that do not appear in the dataset fixtures, so passing them shows the rule is general.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from agent.tests_design import slot_cost, stated_prices  # noqa: E402

CASES = [
    # (text, slot terms from extraction, expected total, why)
    ("A useful comparison requires at least $17 of media per arm plus a one-time $3 setup fee.", {}, 37.0,
     "request minimum + request fee"),
    ("A useful comparison requires at least $40 of media per arm plus a one-time $25 setup fee.", {"media_per_arm_usd": 40}, 105.0,
     "extraction missed the fee: the stated fee is added"),
    ("A useful comparison requires at least $31 of media per arm plus a one-time $9 production fee.",
     {"media_per_arm_usd": 31, "one_time_fee_usd": 0}, 71.0, "extraction returned 0 for the fee: the stated fee is used"),
    ("The agreed media floor is $19 for each arm and the experiment readout setup is $8 once.", {}, 46.0,
     "signed-note phrasing for per-arm floor and setup"),
    ("The agreed media floor is $19 for each arm and the experiment readout setup is $8 once.",
     {"media_per_arm_usd": 19, "one_time_fee_usd": 8}, 46.0, "fee in both slot terms and text is counted once"),
    ("Media is $26 per arm with no setup charge.", {}, 52.0, "explicit no setup charge"),
    ("A useful comparison requires at least $50 of media per arm.", {}, 100.0, "no fee stated"),
    ("Standard costs $41 total, needs 20 assigned users per arm. A useful comparison requires at least $15 of media per arm "
     "plus a one-time $7 setup fee.", {"total_media_usd": 41}, 41.0, "all-in quote: the fee must not be added again"),
    ("Accelerated costs $1,250 total.", {"total_media_usd": 1250}, 1250.0, "all-in quote with a thousands separator"),
    ("The test needs $1,200 of media per arm plus a one-time $150 setup fee.", {}, 2550.0, "thousands separator in per-arm price"),
]


def test_slot_costs():
    for text, slot, expected, why in CASES:
        cost, basis = slot_cost(slot, stated_prices(text))
        assert cost == expected, f"{why}: got {cost} ({basis}), expected {expected}"


def test_no_price():
    cost, basis = slot_cost({}, stated_prices("Recommend a test of a clearer booking cue."))
    assert cost is None and basis == "no price stated"


if __name__ == "__main__":
    test_slot_costs(); test_no_price()
    for text, slot, expected, why in CASES:
        print(f"ok  ${expected:>8,.2f}  {why}")
    print("all cost checks passed")
