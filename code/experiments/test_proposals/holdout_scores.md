# Locked regression set (8 cases), scored once against answer_key.md

B frozen at git tag `B-frozen` (1d90e69) before this run. Allocations and creative eligibility identical to A in all 8.
Checks: R = answers request, S = treatment specificity, C = causal support, D = decision rule, F = feasibility.

| case | A (R S C D F) | B (R S C D F) | what changed |
|---|---|---|---|
| case_50 | 1 0 0 1 1 = 3 | 1 1 1 1 1 = 5 | A compared two different ads in two cities ("$47/day"); B tests ad_01 vs ad_01 with the model check moved first; $50 of $51, Jan 28 → Jan 31 |
| case_88 | 1 0 1 1 0 = 3 | 1 1 1 1 1 = 5 | A ran the test in Chicago and started it Jan 26 (before the Jan 28 slot); B: NYC, Jan 28 → Jan 31, $50 vs $17, short $33, not runnable today |
| case_161 | 1 1 0 1 1 = 4 | 1 0 0 1 1 = 3 | **B worse.** B adds two lines including "free returns if the fit isn't right", an offer the client does not make, and calls the comparison unrandomized from Python's strict wording rule. A's "True to size." is also an unsupported fit claim |
| case_68 | 1 0 0 1 1 = 3 | 1 1 0 1 1 = 4 | A copied the peer's "40% off" (not runnable). B drops the discount and states the peer is not a benchmark, but "Available now in stores" is an unverified availability claim |
| case_216 | 1 0 1 1 1 = 4 | 0 1 1 1 1 = 4 | tie. A is a placeholder ("one follow-up"); B is runnable but trivial ("Explore" → "See") and does not isolate what the full-version comparison left open |
| case_122 | 1 0 1 1 1 = 4 | 1 1 1 1 1 = 5 | A placeholder ("with a"); B: larger crop of the oolong drink; $54 vs $37, short $17 |
| case_490 | 1 0 1 1 1 = 4 | 1 1 1 1 1 = 5 | A placeholder ("with an"); B: booking line "Book a test drive at a participating Renault dealer…"; $56 vs $41, short $15 |
| case_38 | no test (correct) = 5 | no test (correct) = 5 | – |
| **total** | **30 / 40** | **36 / 40** | |

Separate counts (of 8): specificity A 2, B 7 · causal support A 5, B 5 · feasibility A 7, B 8.

Known baseline failures: case_88 fixed (start date, market, shortfall); case_68 fixed (no copied discount; peer not a benchmark).
New errors introduced by B: case_161 "free returns" offer claim and a two-element change; case_68 unverified "in stores" claim.
