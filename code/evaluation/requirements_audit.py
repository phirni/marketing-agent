"""Which requests actually require creative recommendations or a proposed test?

Shared by the evaluator (to warn only on genuine omissions) and by the audit report.
The rules read the request text; they were written by reading every request family behind
the evaluator's earlier broad warnings (see evaluation/omissions_audit.md).
"""
from __future__ import annotations

import re

# The request explicitly asks for something about the creative itself: what to keep/show,
# an edit, a brief, a cue, an idea from a peer, or cites creative evidence.
NEEDS_CREATIVE = re.compile(
    r"keep visible|should remain in the artwork|visual cue must survive|cue belongs|brief for|should .{0,40}see in the image|"
    r"what should the ad say|idea from the peer|apply the proposed creative edit|credits a single creative edit|cards should survive|"
    r"what must be displayed|cite the specific timestamp, image detail, or line of copy|single creative edit|next edit|"
    r"write a testable sentence|opening-shot test|what the two selected messages emphasize|which detail is worth borrowing|"
    r"production rule|what can be credited to the new opening|credit the new opening|which message can travel|show the color choices", re.I)

# The request asks for a test design (not 'test drive' / 'test-mode' wording, not just a completed test).
_TEST_NOISE = re.compile(r"test[- ]drives?|test[- ]mode|starter tests?|assigned tests|passing tests?|the tests\b", re.I)
NEEDS_TEST = re.compile(
    r"(propose|recommend|design|draft|specify|sketch|suggest)\b[^.?]{0,80}\b(test|comparison|experiment|A/B)|"
    r"how would you test|what should happen to the test|follow-up (A/B )?test|what should a follow-up isolate|"
    r"next test need|clean comparison|controlled (next )?test|test slot|opening-copy test|run a meaningful|"
    r"can the team apply the proposed creative edit|what part of the design would you change|"
    r"whether the proposed creative comparison|recommend a comparison|copy experiment|experiment|propose one way|in a follow-up|"
    r"\btest that surfaces|opening test|price the test|buy the [\w -]{0,40}test", re.I)

CONDITIONAL_TEST = re.compile(r"Recommend a follow-up creative test for ad_\d+ only if", re.I)


def needs_creative(question: str) -> bool:
    return bool(NEEDS_CREATIVE.search(question))


def needs_test(question: str) -> bool:
    if CONDITIONAL_TEST.search(question):
        return True  # must state whether the condition holds
    return bool(NEEDS_TEST.search(_TEST_NOISE.sub(" ", question)))
