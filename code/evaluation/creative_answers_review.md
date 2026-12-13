# Creative answers: template vs model (validated)

Genuine omissions (see `omissions_audit.md`) are answered by `Qwen/Qwen4-35B-A3B` from a case brief limited to evidence
visible at the cutoff. Python validates ids, quotes, timestamps and the 'established' label, which is allowed only with
a clean (randomized, uncontaminated) completed comparison that changed that element and met the secondary limit.
Everything else is a hypothesis that needs a test.

Cases answered by the model: 114. Validator actions: {'unverified quote': 5, 'source ad_198': 1, 'source ad_199': 1, 'dropped unknown': 4, 'source None': 2, 'source ad_204': 2, 'source scope_1355': 2, 'source scope_1356': 2, 'source ad_132': 2, 'source ad_131': 2}.

## case_41

Request: The account team credits a single creative edit for the improvement in confirmed free-gift claims. What can we claim and where could we repeat it? A gift claim counts once an eligible participant receives confirmation that their bar will be sent.

**Template:**

- ad_147 · opening line of the copy: Keep the current opening line; test changes in a controlled A/B. (ref: Find a participating Secret Santa poster to start your gift claim.)

**Model, after validation:**

- ad_147 · Opening copy line · **established**: Keep the opening line "Find a participating Secret Santa poster to start your gift claim." as the first line of copy. This is the single edit that drove the improvement. — ref: ab-test_41: ad_147 (arm_02) added this opening line vs ad_21 (arm_01) control. Cost per outcome dropped from $8.64 to $3.80 (−56%). Rejected-eligible-area-claim rate 6.86% vs 7.27%, both within ≤8%. — source `ab-test_41`. Completed A/B test ab-test_41 changed exactly one element (added opening line). Primary metric (cost_per_outcome) improved from $8.64 to $3.80. Secondary limit (rejected_eligible_area_claim_rate ≤8%) met by both arms. Result directly supports keeping this edit.
- ad_147 · CTA label · **hypothesis**: Keep CTA as "Learn More". No evidence in the brief that changing the CTA would help or hurt; the test held it fixed. — ref: ab-test_41 held CTA label fixed at "Learn More" across both arms. — source `ab-test_41`. CTA was not varied in the completed test. To establish whether a different CTA (e.g., "Claim Your Gift") improves cost_per_outcome, a new two-arm test varying only the CTA label would be needed.
- ad_21 · Opening copy line · **established**: Add the opening line "Find a participating Secret Santa poster to start your gift claim." to ad_21's copy to replicate the improvement seen in ad_147. — ref: ad_21 is the control without the opening line ($8.64/outcome). ad_147 with the line achieved $3.80/outcome in ab-test_41. — source `ab-test_41`. The completed test directly compared ad_21 (no opening line) vs ad_147 (with opening line) under identical conditions. The edit reduced cost_per_outcome by 56% while keeping rejected_eligible_area_claim_rate within the ≤8% limit.
- None · Opening copy line — repeat in other scopes · **hypothesis**: Replicate the opening-line edit ("Find a participating Secret Santa poster to start your gift claim.") in any future or existing Cadbury gift-claim ads in other scopes/regions to test generalizability beyond Greater London. — ref: ab-test_41 was run only in Greater London (2026-11-23). No evidence yet on whether the edit generalizes to other regions or audiences. — source `ab-test_41`. The test was geographically limited to Greater London. To establish generalizability, run the same A/B (with vs. without opening line) in at least one additional scope/region. Decision rule: adopt if cost_per_outcome improves and rejected_eligible_area_claim_rate stays ≤8%.

## case_219

Request: Seattle needs one version of the Starbucks pickup ad for the next booking. Review the two delivery blocks behind the reported caption lift. Can we credit the new opening and promote it, or does the next test need a different assignment? Count the first paid app order from an attributed new install only when a participating store fulfills it.

**Template:**

- ad_13 · opening line of the copy: Keep the current opening line; test changes in a controlled A/B. (ref: On a tight break?)

**Model, after validation:**

- ad_146 · opening_line · **hypothesis**: Keep the added opening line "Choose a pickup time in the Starbucks app before you leave." but do not promote it yet — the test that introduced it was contaminated by audience expansion and cannot establish causation. — ref: ab-test_219 result shows arm_02 at $4.58/outcome vs arm_01 at $8.46/outcome, but the brief states: "The assignment not clean… the difference cannot be credited to the change." — source `ab-test_219`. The raw result favors ad_146, but automatic audience expansion replenished both arms from the general Seattle install pool after the first treatment block, and the late delivery never used the first-install assignment roster. A clean A/B test with fixed first-install assignment throughout is needed to establish the opening line's effect.
- ad_13 · copy · **hypothesis**: Retain ad_13 copy as the control arm in the next test; no change to its text. — ref: ad_13 copy: "On a tight break? Order in the Starbucks app and choose a pickup time at a participating store." — source `ad_13`. ad_13 is the current live variant with a known cost_per_outcome of $8.46 and uninstall rate 8.73% (within 10% limit). It serves as the baseline for the next clean test. (Python: no completed comparison isolates this element, so it is a hypothesis.)

## case_275

Request: The Renault dealer group needs a brief for one new still-image ad for Greater London. What should a small-fleet owner see in the image, and what should the ad say? Review Renault’s existing ads and Ford Pro UK’s creative. Explain which detail is worth borrowing and how the idea might help bring buyers to an eligible Kangoo E-Tech test drive. Give your spend recommendation for the current ads separately. Count one att

**Template:**

- ad_76 · opening line of the copy: Keep the current opening line; test changes in a controlled A/B. (ref: Run a small fleet?)

**Model, after validation:**

- None · image_subject · **hypothesis**: Show a small fleet (2–3) of Kangoo E-Tech vans parked at a recognizable Greater London business yard or depot, with a small-fleet owner figure inspecting one van. This mirrors the winning ad's audience callout ('Run a small fleet?') and makes the target viewer self-identify instantly. — ref: ad_76 copy: 'Run a small fleet? Book a Kangoo E-Tech electric test drive with a participating Renault dealer and see how it fits your workday.' — source `ad_76`. ad_76 vs ad_75 completed comparison: ad_76 achieved $6.32/outcome vs $10.00 (37% lower cost_per_outcome) and dealer_no_show_rate 13.64% within 18% limit. The small-fleet framing and booking CTA drove the improvement. (Python: no completed comparison isolates this element, so it is a hypothesis.)
- None · copy_audience_callout · **hypothesis**: Open with a direct small-fleet question, e.g., 'Managing 2–5 vans in London?' to immediately qualify the viewer and signal relevance, then pivot to the test-drive offer. — ref: ad_76 copy opens 'Run a small fleet?' — ad_75 copy opens with a vague question 'Could the Kangoo E-Tech electric work for your next route?' — source `ad_76`. Completed comparison: ad_76's direct audience callout ('Run a small fleet?') paired with booking CTA yielded $6.32/outcome and 13.64% no-show rate, beating ad_75's $10.00 and 33.33% no-show rate on both metrics. (Python: no completed comparison isolates this element, so it is a hypothesis.)
- None · cta · **hypothesis**: Use 'Book Now' as the CTA to drive directly to test-drive scheduling rather than an informational page. — ref: ad_76 CTA 'Book Now' vs ad_75 CTA 'Learn More'; Ford Pro UK ad_77 also uses 'Book Now' for its test-drive offer — source `ad_76`. Completed comparison: ad_76 (Book Now) achieved 13.64% no-show rate within limit and $6.32/outcome; ad_75 (Learn More) had 33.33% no-show rate, excluded. Booking-oriented CTA correlates with qualified, attended test drives. (Python: no completed comparison isolates this element, so it is a hypothesis.)
- None · copy_incentive_or_grant_mention · **hypothesis**: If a relevant UK grant or purchase incentive applies to the Kangoo E-Tech, add a brief mention (e.g., 'Plug-in Van Grant eligible') to increase urgency. Test whether this improves cost_per_outcome without raising no-show rate. — ref: Ford Pro UK ad_78 copy: 'Eligible for the £5,000 Gov Plug-in Van Grant. Find out more today' — demonstrates peer use of grant as a hook — source `ad_78`. No completed comparison in the brief tests grant/incentive copy for Kangoo E-Tech. Test needed: run two arms of the new ad, one with and one without a grant mention, on cost_per_outcome with dealer_no_show_rate ≤ 18%.
- Validator: ['dropped unknown ad id new_still_ad', 'dropped unknown ad id new_still_ad', 'dropped unknown ad id new_still_ad', 'dropped unknown ad id new_still_ad']

## case_625

Request: We need to book the Renault dealer-calendar placement in Greater London today. Compare the copy and artwork of both apparently eligible units to the signed conditions. Which one can be reserved, and what exact cue belongs in future dealer-calendar artwork? Count one attended test drive in the featured electric trim per eligible business.

**Template:**

- ad_76 · Book Now: Keep this element in the served creative. (ref: served CTA is 'Book Now')

**Model, after validation:**

- ad_76 · CTA · **hypothesis**: Keep CTA 'Book Now' — it is the only CTA that passes the creative rule and is present in the eligible unit. — ref: ad_76 served CTA is 'Book Now' → pass (ad-limit_692) — source `ad-limit_692`. Completed comparison: ad_75 with 'Learn More' failed the cta_equals rule; ad_76 with 'Book Now' passed. ad_76 is the only eligible unit. (Python: no completed comparison isolates this element, so it is a hypothesis.)
- ad_76 · Artwork / visual · **hypothesis**: Keep artwork showing 'RENAULT KANGOO E-TECH ELECTRIC' text label above the vehicle — this is the cue that belongs in future dealer-calendar artwork to confirm the exact E-Tech Electric trim. — ref: ad_76 visual_present rule passed: 'The text RENAULT KANGOO E-TECH ELECTRIC is displayed on the image above the vehicle.' — source `ad-limit_692`. Completed comparison: ad_75 artwork showed a visible exhaust pipe (combustion model) and failed; ad_76 artwork with explicit E-Tech Electric label passed. The text label cue is the differentiating element. (Python: no completed comparison isolates this element, so it is a hypothesis.)
- ad_76 · Copy · **hypothesis**: Keep copy referencing 'participating Renault dealer' — this satisfies the participating-dealer invitation rule and is required for dealer-calendar eligibility. — ref: ad_76 text_anywhere rule passed: 'The ad copy explicitly mentions booking with a participating Renault dealer.' — source `ad-limit_692`. Completed comparison: ad_75 copy lacked any participating-dealer mention and failed; ad_76 copy included it and passed. (Python: no completed comparison isolates this element, so it is a hypothesis.)
- ad_75 · CTA · **hypothesis**: If ad_75 is ever revised, change CTA from 'Learn More' to 'Book Now' to match the passing rule. — ref: ad_75 served CTA is 'Learn More' → fail (ad-limit_695) — source `ad-limit_695`. Completed comparison confirms 'Book Now' passes and 'Learn More' fails the cta_equals rule. (Python: no completed comparison isolates this element, so it is a hypothesis.)

## case_85

Request: Review the A/B report for fulfilled first app orders. Can the team apply the proposed creative edit in Colorado before the next flight? Use the first paid app order after an ad-attributed new install, once the order is fulfilled.

**Template:**

- ad_97 · opening line of the copy: Keep the current opening line; test changes in a controlled A/B. (ref: Looking for early-access drops?)

**Model, after validation:**

- ad_174 · ad_copy_opening_line · **hypothesis**: Keep the added opening line "Check the PUMA app for products you can order during the drop." before the existing body copy. The edit reduced cost_per_outcome from $5.68 to $3.24 (−43%) at equal spend. — ref: ab-test_85: arm_02 (ad_174) $3.24/outcome vs arm_01 (ad_97) $5.68/outcome on $476.84 each — source `ab-test_85`. Primary metric (cost_per_outcome) improved 43%, but secondary metric seven_day_uninstall_rate is pending for ad_174. Cannot confirm the edit meets the ≤10% uninstall limit. Test: complete the 7-day uninstall measurement for ad_174 cohort; if rate ≤10%, promote to established.
- ad_97 · ad_copy · **hypothesis**: Retain as control baseline. Copy "Looking for early-access drops? Check what's available in the PUMA app before placing your first order." is the current eligible variant but costs 75% more per outcome than the edited version. — ref: ab-test_85: arm_01 (ad_97) $5.68/outcome, seven_day_uninstall_rate 9.47% — source `ab-test_85`. ad_97 is the only eligible variant (secondary metric confirmed at 9.47% ≤ 10%). It remains the fallback if ad_174's uninstall rate exceeds 10%. (Python: no completed comparison isolates this element, so it is a hypothesis.)
- Proposed test: varied ['ad_copy: presence of opening line "Check the PUMA app for products you can order during the drop."']; decision rule: Promote ad_174 copy to full allocation only if cost_per_outcome is at or below $5.68 AND seven_day_uninstall_rate ≤ 10% at 7-day measurement close. If uninstall rate exceeds 10%, retain ad_97 copy and iterate on a different creative element.
