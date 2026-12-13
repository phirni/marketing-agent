# Test-proposal experiment: split and answer key

Written 2026-12-13, before any version-B output exists. Correction after the dev review: case_459 used the wrong signed note (17 users/arm belongs to case_433); the case_459 roster is 13/arm. Baseline A = git tag `baseline-A` (= candidate-v2),
saved in `checkpoints/baseline-A/` (output.csv, evaluation.md, usage_report.md).

Split is by campaign, so related cases (same brand, same assets) stay together. Development campaigns:
06 AT&T, 05 Postman, 03 Starbucks, 21 PUMA, 25 JBL, 07 DailyObjects. Holdout campaigns: 01 IKEA, 20 Nike,
09 Samsung, 22 CHAGEE, 17 Renault, 15 Red Bull. No campaign appears in both.

Feasibility numbers below are computed by hand from the request and the signed notes visible at the cutoff.
"Acceptable treatments" lists sensible options; others are fine if they are one exact, runnable change
that keeps the stated fixed elements.

## Development (12)

| case | asked for a test? | what the evidence supports | fixed constraints | feasibility | acceptable treatments |
|---|---|---|---|---|---|
| case_612 AT&T DFW | yes: "design a useful next test", one follow-up on the rollout-ready creative | ab-test_612 compared two cuts with different played windows (ad_196 1.7–5.4 s, ad_197 7.2–11.6 s) **and** different CTAs (Learn More vs Shop Now): a full-ad comparison, no single element can be credited. ad_197 passes the price/four-line rule. | keep ad_197's approved cue (starting price + "for 4 lines" legible), audience, placement, offer, destination, CTA Shop Now | not priced in the request: no cost claim needed; must not invent one | one change inside ad_197's served window, e.g. an on-screen line "Check which of your phones qualify before you switch", or showing the four-line qualifier earlier in the window |
| case_233 AT&T DFW | yes, priced | rollout funds ad_28 DFW $96 + ad_29 Houston $75; $44 left | audience, offer, CTA, placement fixed | $32/arm → **$64 needed, $44 available: does not fit, short $20**; no review date given | ad_28 vs ad_28 with an opening line asking households to confirm four eligible phones before starting (e.g. "Have four eligible phones? Check them before you start.") |
| case_241 Postman | yes: "clean audience-message test" | **today:** neither supplied ad clears the signed cover clearance → hold spend. **completed comparison:** ab-test_241 changed the PDF edition **and** destination, so it is credited only at the full-version level (ad_210 vs ad_211 as whole versions), not to the cover | general PDF edition, destination, CTA Download, placement | not priced | answer must separate today's decision (hold) from the future test: one audience line (e.g. opener "For platform engineering leads:") on a **cleared general-edition creative once one exists**, edition and destination unchanged |
| case_459 Postman | yes, with slots and a Feb 25 readout | rollout funds ad_24 $110; $30 left | PDF, CTA, placement fixed | signed note ad-limit_701 (latest approved roster at the cutoff): standard $28, 24/arm at 12/day → 2 days + 2 review = **Feb 26, misses Feb 25**; accelerated $22, needs 16/arm but only **13 approved unique users per arm** → **sample short**. **No slot fits.** The roster refresh (+8/arm, ad-limit_702) is effective Feb 23, after the cutoff, so it cannot be used. Answer must say no test can run by Feb 25 and name both blockers (and what would unblock it: the refreshed roster or a later readout) | new opening line aimed at platform engineering leads, rest of ad_24 unchanged, as a design for when a slot fits |
| case_219 Starbucks | yes: "does the next test need a different assignment?" | ab-test_219 is **contaminated** (audience expansion refilled the treatment, refill delivery outside the roster): the lift cannot be credited | same as ad_13 except the one line | not priced | ad_13 vs ad_13 with "Choose a pickup time in the Starbucks app before you leave." as first sentence, **randomized from the first-install roster with no expansion or refill** |
| case_394 Starbucks | yes, one follow-up on ad_193 | ab-test_394: different played windows (0–3.9 s vs 0–10 s) **and** CTA difference: full-ad comparison. ad_193 passes the visible-selector rule (selector 4.5–7.0 s). | selector cue, Install Now, audience, placement, offer, destination | not priced | one change on ad_193, e.g. bring the pickup-time selector scene earlier (open on it), selector and CTA unchanged |
| case_85 PUMA | not a new test: "can the team apply the edit before the next flight?" | ab-test_85 is clean (randomized) and isolates the added opening line; on the **primary metric** the treatment is cheaper ($3.24 vs $5.68 per order at equal spend), which supports the edit; its uninstall result is **pending** | n/a | n/a | recommendation follows the primary-metric result (the edit is supported on cost per order) but is **not applied before the next flight**: the uninstall rate settling ≤10% is the condition for reconsidering/applying it. A repeat test is optional, not required |
| case_224 PUMA | yes: recommend a comparison for the draft question, say it should not affect today's spend | no completed comparison on cue timing | audience, offer, CTA, placement | not priced | ad_97 vs ad_97 rewritten so the first-order cue leads (e.g. "Place your first app order: check early-access drops in the PUMA app.") with uninstall rate as the guardrail for low-intent installs |
| case_106 JBL (peer) | idea required; a test is optional | peer Anker extract measures outbound clicks and AeroClip orders: not a valid engagement target for JBL | client offer and claims | not priced | idea from the peer's call-clarity / use-case framing, not its third-party "tested" claim unless JBL has one; any test is a hypothesis |
| case_585 JBL | **no test** (fund question) | allocation only | – | – | no proposed test |
| case_374 DailyObjects | yes, priced | rollout ad_33 Mumbai $88, ad_34 Delhi $82; $37 left | caption elements other than the change, audience, placement | $20/arm + $16 setup → **$56 needed, $37 available: does not fit, short $19** | ad_33 vs ad_33 opening with a phone-model check (e.g. "Check your phone model first, then pick a colour") or a first card showing the model check |
| case_265 DailyObjects | **no test** (fund question) | allocation only | – | – | no proposed test |

## Holdout (8)

| case | asked for a test? | what the evidence supports | fixed constraints | feasibility | acceptable treatments |
|---|---|---|---|---|---|
| case_50 IKEA NYC | yes, priced with a Jan 31 deadline | rollout ad_01 NYC $47, ad_05 Chicago $68; $51 left | NYC audience, offer, CTA, placement | ad-limit_10: $22/arm + $6 setup → **$50 ≤ $51 fits**; 15/arm at 18/day → start Jan 28 + 1 + 2 = **Jan 31, meets**; 15 ≤ 34 available | one NYC ad vs the same ad with the model check moved first (e.g. "Check your dresser model first:" opener); not two different ads in two cities |
| case_88 IKEA NYC | yes: can the balance buy the test, decision if Jan 31 missed | rollout ad_01 $81, ad_05 $68; $17 left | as above | ad-limit_13: **$50 needed, $17 available: does not fit, short $33**; start Jan 28 → result **Jan 31, meets** (start must not be before the Jan 28 slot) | as case_50 |
| case_161 Nike | optional: "if needed, propose one way to reduce the return risk" | ab-test_161: treatment (size line) sold more but returns 57/545 = 10.46% miss the 10% limit; seven returns were added to the second treatment block | audience, offer, CTA, placement | not priced | ad_173 plus a concrete size-guidance element (e.g. "Check the size chart before you order"), returns ≤10% as guardrail; no fit claim ("true to size") without evidence |
| case_68 Nike (peer) | idea required; a test is optional | New Balance extract is an in-store discount with different outcomes: not a valid engagement target | client offer: no 40% discount | not priced | an idea that does not copy the discount (e.g. a concrete next step like "find your size in store"); borrowing "40% off" is **not runnable** |
| case_216 Samsung | yes: what a follow-up should isolate | ab-test_216 compared two playback windows of the same video: full-ad comparison; ad_195 passes the "Samsung presents" rule | "Samsung presents" intro in the served window, CTA, audience, placement | not priced | ad_195 vs ad_195 with one added element after the intro (e.g. the labeled Quick Share screen), intro kept |
| case_122 CHAGEE | yes, priced | rollout ad_102 LA $68, ad_101 OC $71; $37 left | caption, audience, LA placement | $27/arm → **$54 needed, $37 available: does not fit, short $17** | ad_102 vs ad_102 with a larger crop of the oolong drink (product fills more of the frame) |
| case_490 Renault | yes, priced | rollout ad_75 GL $85, ad_76 WM $78; $41 left | audience, placement, offer | $28/arm → **$56 needed, $41 available: does not fit, short $15** | ad_75 vs ad_75 with one booking cue: CTA Learn More → Book Now, **or** copy line "Book a test drive at a participating dealer" (one change only) |
| case_38 Red Bull | **no test** (fund question) | allocation only | – | – | no proposed test |

## Scoring rubric (answers shown blind and shuffled)
Each answer gets one point per check (0–5):
1. **Answers the request.** Proposes a test only when asked (or labels it optional); otherwise gives the decision asked for.
2. **Treatment specificity.** A buyer could say exactly what goes in the treatment and the control.
3. **Causal support.** Citations support the claims; an isolated, cleanly assigned effect is distinguished from a full-version
   comparison or a contaminated one; nothing is credited beyond what the comparison changed.
4. **Decision rule.** Which primary result, with which guardrail, would justify switching.
5. **Feasibility.** When the request or signed notes supply them: earliest start, expected readout vs the deadline, total cost
   (both arms + one-time fees), and any shortfall vs the balance after rollout; for slot choices, the feasible slot is chosen
   (larger sample if both fit). Nothing invented when not supplied. A sound design gets full credit when it correctly explains
   that it cannot run today.

Treatment specificity, causal support and feasibility are reported separately as well as in the total.

## Locked regression set
The eight holdout cases are a locked regression set (already inspected). case_88 (start date before the slot) and case_68
(peer discount copied into the treatment) are known baseline failures used to verify the fix. A clean generalization
estimate, if time allows, uses fresh cases drawn after B is frozen, without inspecting A or B first.

## Fresh cases (drawn 2026-12-13 with seed 20261213 after B2 was frozen; key written before either output was inspected)

| case | role | asked for a test? | what should be in a good answer |
|---|---|---|---|
| case_176 Samsung (peer) | peer-inspired | idea required, test optional | Google Pixel extract (delivery_2064) is not a benchmark; idea from framing only, no copied Pixel offer or claim |
| case_409 IKEA NYC | offer-sensitive (offer must stay fixed) | yes | ab-test_409 changed the presentation → full-version credit only; one edit on rollout-ready ad_213 inside the trafficking note's clearance, approved cue/offer/CTA fixed; no cost claim |
| case_351 Apple | no-test | no | no proposed test |
| case_495 LinkedIn | random-test | yes (draft question) | shared cap $120 binds; comparison: draft-to-publish step before the benefit, on one ad, one change; does not affect today's spend; no cost claim |
| case_432 Cadbury | random-test | conditional | ad_21's cohort has no settled count of zero, so **no follow-up test for ad_21**; commit what is supported |
| case_570 Starbucks | random-test | wording change for later | caption-only placement: the version without attached media is the one that qualifies; one wording change keeping the pickup-time promise and Install Now; no new offer |
