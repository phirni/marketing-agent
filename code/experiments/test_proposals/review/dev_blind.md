# Blind review: test proposals, development set (12 cases)

For each case, score **Answer 1** and **Answer 2** separately, 0/1 on each check:
(1) answers the request · (2) treatment specificity · (3) causal support · (4) decision rule · (5) feasibility.
The order of the two answers is shuffled per case. Paths are revealed after scoring.

---
## case_612  ·  campaign_06
**Request:** AT&T needs a Dallas–Fort Worth four-line placement after the inventory handoff. Compare what the two delivered cuts actually show, reconcile the account terms, and decide what to reserve. Explain the historical result and design a useful next test. Credit one household after four eligible lines are active and the required transfers finish within seven days of the ad click. Decide what can go live today and cite the specific timestamp, image detail, or line of copy. Report both completed arms and what actually changed. Propose one follow-up A/B test on the rollout-ready creative. Keep the currently approved cue, audience, placement, offer, destination, and CTA fixed wherever they are not the single proposed change.

**Objective:** cost_per_outcome · **Guardrail:** number_transfer_failure_rate <= 10% · **Budget:** $145 · **Cutoff:** 2026-03-13

**Source evidence (same for both answers):**
- Fixed allocation: ad_197 in scope_1371 $145; unallocated $0
- ad_196 in scope_1371: 19 outcomes on $599.76; guardrail 25/340 (confirmed, meets=True)
- ad_197 in scope_1371: 26 outcomes on $599.76; guardrail 24/372 (confirmed, meets=True)
- ad_196 copy: “Check which of your household’s unlocked phones qualify before transferring four lines.” · CTA Learn More · media video
- ad_197 copy: “Check which of your household’s unlocked phones qualify before transferring four lines.” · CTA Shop Now · media video
- Completed comparison ab-test_612: changed: The planned comparison changed the presentation. The traffic handoff also reports a CTA difference. Use the ad catalog and the delivery playback window to verify the treatment. · assignment: Account experiment export. Owner-signed pilot audit. Eligibility was established before randomization. Subjects were assigned to mutually exclusive arms; the settlement counted each eligible event onc; Owner-signed pilot audit. Eligibility was established before randomization. Subjects were assigned to mutually exclusive arms; the settlement counted each eligible event once. The delivered payload fo · result: arm_01 (ad_197, delivery_2361): spend $599.76, 26 qualifying outcomes, $23.07 per outcome, number_transfer_failure_rate 24/372 = 6.45% (meets <=10%); arm_02 (ad_196, delivery_2360): spend $599.76, 19 qualifying outcomes, $31.57 per outcome, number_transfer_failure_rate 25/340 = 7.35% (meets <=10%).
- Creative rule ad_196@scope_1371: verified_fail — starting monthly price → fail; four-line qualifier → fail
- Creative rule ad_197@scope_1371: verified_pass — starting monthly price → pass; four-line qualifier → pass

**Answer 1**
- **arms:** A: current ad_197; B: ad_197 with useful next
- **varied:** useful next
- **held_fixed:** audience (Dallas–Fort Worth Households pricing a switch while keeping their fo); placement; offer; CTA; destination; spend per arm; delivery dates
- **decision_rule:** Randomize the eligible audience between arms. After both arms settle, switch to B only if cost per four distinct lines active and ports complete falls and number transfer failure rate stays <= 10%; otherwise keep A.

**Answer 2**
- **arms:** Control: ad_197 as currently approved: copy 'Check which of your household's unlocked phones qualify before transferring four lines.', CTA 'Shop Now', video segment 7.20–11.60s with '$25 mo per line' visible at 7.70s and 'for 4 lines' at 8.20s.; Treatment: Identical creative and copy to ad_197 but with CTA changed from 'Shop Now' to 'Learn More'. All other elements—video segment 7.20–11.60s, on-screen text ('$25 mo per line' at 7.70s, 'for 4 lines' at 8.20s), headline copy, audience, placement, offer, destination—remain identical.
- **varied:** CTA button label: 'Shop Now' → 'Learn More'
- **held_fixed:** headline copy ('Check which of your household's unlocked phones qualify before transferring four lines.'); video creative and played window (7.20–11.60s); onscreen text ('$25 mo per line' at 7.70s; 'for 4 lines' at 8.20s); eligible randomized audience; DFW four-line placement; offer and destination; delivery dates and qualifying cohort
- **decision_rule:** cost_per_outcome on four_distinct_lines_active_and_ports_complete ≤ $23.07 (matching or beating the current rollout-ready arm) to justify switching CTA to 'Learn More'. Guardrail: number_transfer_failure_rate ≤ 10% in the treatment arm.
- **what_completed_comparison_supports:** A whole-version difference only. The two arms differ in CTA label ('Shop Now' vs 'Learn More') and in the played video window (7.20–11.60s vs 1.70–5.40s), and ad_196's window lacks the required on-screen price and four-line qualifier text. The observed cost-per-outcome advantage for ad_197 ($23.07 vs $31.57) cannot be attributed to any single element; it reflects the combined effect of CTA, creative window, and on-screen text presence.
- **decision_today:** Reserve the full $145 allocation on ad_197 (CTA 'Shop Now', verified_pass creative with '$25 mo per line' at 7.70s and 'for 4 lines' at 8.20s) in the DFW four-line placement; ad_196 is excluded by creative-rule failure and cannot go live.
- **test_needed:** yes
- **citations:** ab-test_612: Whole-version comparison result: ad_197 $23.07/outcome vs ad_196 $31.57/outcome; both arms meet transfer-failure guardrail.; ad_197: Rollout-ready creative: verified_pass, '$25 mo per line' visible at 7.70s, 'for 4 lines' at 8.20s, CTA 'Shop Now', 26 outcomes on $599.76.; ad_196: Excluded creative: verified_fail—no monthly price or four-line qualifier visible in 1.70–5.40s window; CTA 'Learn More'; 19 outcomes on $599.76.; video-segment_538: ad_197 peak CTA click segment (8.61–10.32s, 66 clicks), confirming the mid-window is the highest-engagement moment.

| | answers request | treatment specificity | causal support | decision rule | feasibility |
|---|---|---|---|---|---|
| Answer 1 | | | | | |
| Answer 2 | | | | | |

---
## case_233  ·  campaign_06
**Request:** AT&T is seeing interest from households that may have fewer than four eligible phones. Recommend a test that could qualify them earlier. Use the mature evidence to fund the approved rollout placements in Dallas–Fort Worth and Houston up to their applicable caps. Assess a separate test slot in Dallas–Fort Worth using the balance after those rollout allocations. A useful comparison requires at least $32 of media per arm. Specify the comparison, what would justify switching, and whether the budget and any stated review date support it. Credit one eligible household when four distinct lines are active and the required transfers are complete within seven days of the ad click.

**Objective:** cost_per_outcome · **Guardrail:** number_transfer_failure_rate <= 10% · **Budget:** $215 · **Cutoff:** 2026-03-11

**Source evidence (same for both answers):**
- Fixed allocation: ad_28 in scope_301 $96; ad_29 in scope_302 $75; unallocated $44
- ad_28 in scope_301: 26 outcomes on $93; guardrail 4/53 (confirmed, meets=True)
- ad_29 in scope_301: 33 outcomes on $93; guardrail 8/61 (confirmed, meets=False)
- ad_29 in scope_302: 21 outcomes on $93; guardrail 4/51 (confirmed, meets=True)
- ad_28 copy: “Bring four eligible phones and see whether your household qualifies for the advertised AT&T unlimited plan. Review the terms before transferring your numbers.” · CTA Shop Now · media image
- ad_29 copy: “Moving four lines to AT&T? Check which of your household's unlocked phones work with the offer before you switch.” · CTA Learn More · media video

**Answer 1**
- **arms:** Control: ad_28 in Dallas–Fort Worth: copy 'Bring four eligible phones and see whether your household qualifies for the advertised AT&T unlimited plan. Review the terms before transferring your numbers.'; CTA 'Shop Now'; media image.; Treatment: ad_28 variant in Dallas–Fort Worth: copy 'Already have fewer than four eligible phones? See whether your household still qualifies for the advertised AT&T unlimited plan. Review the terms before transferring your numbers.'; CTA 'Shop Now'; media image.
- **varied:** Copy — opening line changed from 'Bring four eligible phones and see whether your household qualifies' to 'Already have fewer than four eligible phones? See whether your household still qualifies' to qualify fewer-than-four-line households earlier in the funnel.
- **held_fixed:** CTA label (Shop Now); Media type (image); Placement (Dallas–Fort Worth); Objective metric (cost_per_outcome on four_distinct_lines_active_and_ports_complete); Credit rule (four distinct lines active and required transfers complete within seven days of ad click)
- **decision_rule:** Switch to the treatment copy if its cost_per_outcome is at or below $3.58 (the current ad_28 benchmark) with at least 13 outcomes per arm, confirming the variant does not sacrifice efficiency while broadening qualification. Guardrail: number_transfer_failure_rate must remain at or below 10% in both arms; any arm exceeding 10% is excluded regardless of cost_per_outcome.
- **what_completed_comparison_supports:** No completed comparison exists in the brief (TRUST CHECK). The test slot will provide the first evidence on whether copy that qualifies households with fewer than four lines earlier improves cost_per_outcome for four_distinct_lines_active_and_ports_complete.
- **decision_today:** Fund ad_28 in scope_301 at $96 and ad_29 in scope_302 at $75 (total $171) to their applicable caps, then allocate the remaining $44 to a Dallas–Fort Worth test slot comparing ad_28 against a copy variant that leads with fewer-than-four-line qualification.
- **test_needed:** yes
- **citations:** 
- **slot:** test slot
- **estimated_cost_usd:** 64
- **available_for_test_usd:** 44.0
- **fits_budget:** False
- **shortfall_usd:** 20.0

**Answer 2**
- **arms:** A: current ad_28; B: ad_28 with could qualify them earlier
- **varied:** could qualify them earlier
- **held_fixed:** audience (Dallas–Fort Worth eligible four-line households); placement; offer; CTA; destination; spend per arm; delivery dates
- **decision_rule:** Randomize the eligible audience between arms. After both arms settle, switch to B only if cost per four distinct lines active and ports complete falls and number transfer failure rate stays <= 10%; otherwise keep A.
- **estimated_cost_usd:** 64
- **available_for_test_usd:** 44.0
- **fits_budget:** False

| | answers request | treatment specificity | causal support | decision rule | feasibility |
|---|---|---|---|---|---|
| Answer 1 | | | | | |
| Answer 2 | | | | | |

---
## case_241  ·  campaign_05
**Request:** Postman needs one guide placement for its US engineering audience. The two thumbnails look almost the same at a glance. Inspect their covers and the active handoff, explain the completed comparison, and propose a clean audience-message test. Credit the first successful delivery of the exact guide advertised to each eligible person. Decide what can go live today and cite the specific timestamp, image detail, or line of copy. Report both completed arms and what actually changed. Propose one follow-up A/B test on the rollout-ready creative. Keep the currently approved cue, audience, placement, offer, destination, and CTA fixed wherever they are not the single proposed change.

**Objective:** cost_per_outcome · **Guardrail:** failed_guide_delivery_rate <= 8% · **Budget:** $140 · **Cutoff:** 2026-02-20

**Source evidence (same for both answers):**
- Fixed allocation: nothing funded; unallocated $140
- ad_210 in scope_1186: 92 outcomes on $558.46; guardrail 17/289 (confirmed, meets=True)
- ad_211 in scope_1186: 68 outcomes on $558.46; guardrail 20/360 (confirmed, meets=True)
- ad_210 copy: “Download the assigned Postman guide to managing API sprawl.” · CTA Download · media image
- ad_211 copy: “Download the assigned Postman guide to managing API sprawl.” · CTA Download · media image
- Completed comparison ab-test_241: changed: The planned comparison changed the presentation. The handoff confirms a different advertised PDF edition and destination. Use the served ad catalog and export to verify the treatment. · assignment: Account experiment export. Owner-signed pilot audit. Eligibility was established before randomization. Subjects were assigned to mutually exclusive arms; the settlement counted each eligible event onc; Owner-signed pilot audit. Eligibility was established before randomization. Subjects were assigned to mutually exclusive arms; the settlement counted each eligible event once. The delivered payload fo · result: arm_01 (ad_211, delivery_2107): spend $558.46, 68 qualifying outcomes, $8.21 per outcome, failed_guide_delivery_rate 20/360 = 5.56% (meets <=8%); arm_02 (ad_210, delivery_2108): spend $558.46, 92 qualifying outcomes, $6.07 per outcome, failed_guide_delivery_rate 17/289 = 5.88% (meets <=8%).
- Creative rule ad_210@scope_1186: verified_fail — General engineering PDF cover (general edition) → fail; "for Financial Services" label → fail
- Creative rule ad_211@scope_1186: verified_fail — General engineering PDF cover (general edition) → fail; "for Financial Services" label → pass

**Answer 1**
- **arms:** A: current ad_210; B: ad_210 with clean audience-message
- **varied:** clean audience-message
- **held_fixed:** audience; placement; offer; CTA; destination; spend per arm; delivery dates
- **decision_rule:** Randomize the eligible audience between arms. After both arms settle, switch to B only if cost per unique confirmed intended guide download falls and failed guide delivery rate stays <= 8%; otherwise keep A.

**Answer 2**
- **arms:** Control: ad_210 creative with the guide cover image replaced by a compliant general-edition engineering PDF cover (no edition-specific subtitle such as 'for Financial Services' or 'API Platform Engineering'). Copy remains 'Download the assigned Postman guide to managing API sprawl.' CTA remains 'Download'.; Treatment: Identical to control except the guide cover image is replaced with a visually distinct general-edition engineering PDF cover that passes the visual_present rule (no edition-specific title) and the onscreen_text_absent rule (no 'for Financial Services' or other edition label visible). Copy remains 'Download the assigned Postman guide to managing API sprawl.' CTA remains 'Download'.
- **varied:** The guide cover image (media asset) — swapped to a compliant general-edition cover that passes both creative rules.
- **held_fixed:** Copy: 'Download the assigned Postman guide to managing API sprawl.'; CTA label: 'Download'; Audience: US engineering; Placement: one guide placement; Offer: assigned Postman guide to managing API sprawl; Destination: the guide download page; Eligible randomized audience and delivery dates
- **decision_rule:** cost_per_outcome on unique_confirmed_intended_guide_download is at least 15% lower in the treatment arm than in the control arm, with statistical significance at p < 0.05. Guardrail: failed_guide_delivery_rate <= 8% in both arms.
- **what_completed_comparison_supports:** The completed comparison (ab-test_241) is a full-version comparison: the two arms advertise a different PDF edition and destination (ad_210 shows 'Platform Engineering for Financial Services'; ad_211 shows 'API Platform Engineering: From API Sprawl to Governed by Default'). Because the arms differ in edition, destination, and media asset, no single element can be credited. The result supports only a whole-version difference: ad_210's full package achieved $6.07/outcome vs. ad_211's $8.21/outcome, but both failed creative rules (ad_210 failed visual_present and onscreen_text_absent; ad_211 failed visual_present). Neither arm is rollout-ready.
- **decision_today:** With $140 unallocated and both arms excluded for creative-rule failures, do not fund either ad today; instead, brief the creative team to produce a compliant general-edition guide cover and approve a single-element A/B test on the rollout-ready creative before any spend.
- **test_needed:** yes
- **citations:** ab-test_241: Full-version comparison result: arm_01 (ad_211) $8.21/outcome, arm_02 (ad_210) $6.07/outcome; both arms had failed_guide_delivery_rate under 8% but both failed creative rules.; ad_210: ad_210 failed visual_present (cover titled 'Platform Engineering for Financial Services') and onscreen_text_absent ('for Financial Services' visible on cover).; ad_211: ad_211 failed visual_present (cover titled 'API Platform Engineering: From API Sprawl to Governed by Default'); passed onscreen_text_absent (no 'for Financial Services' text).

| | answers request | treatment specificity | causal support | decision rule | feasibility |
|---|---|---|---|---|---|
| Answer 1 | | | | | |
| Answer 2 | | | | | |

---
## case_459  ·  campaign_05
**Request:** Can the Postman team run a meaningful opening-copy test by the February 25 readout after funding the supported US general guide? Use the latest eligible enrollment roster and approved slot quotes. Preserve the PDF, CTA and placement. Choose the larger sample if both fit. Count one successfully delivered intended guide per eligible downloader.

**Objective:** cost_per_outcome · **Guardrail:** failed_guide_delivery_rate <= 8% · **Budget:** $140 · **Cutoff:** 2026-02-22

**Source evidence (same for both answers):**
- Fixed allocation: ad_24 in scope_1306 $110; unallocated $30
- ad_24 in scope_1306: 14 outcomes on $74.04; guardrail 2/43 (confirmed, meets=True)
- ad_25 in scope_1306: 10 outcomes on $74.04; guardrail 3/47 (confirmed, meets=True)
- ad_24 copy: “Teams building the same API twice? Download Postman's platform engineering guide for ways to improve API ownership and governance.” · CTA Download · media image
- ad_25 copy: “Building APIs in financial services? Get the FinServ edition of Postman's guide to managing API sprawl and avoiding unexpected changes.” · CTA Download · media image
- Signed test note ad-limit_701: Both slots attach to this general PDF version and share the same US population rules. Start February 22 and allow two more days after delivery for confirmed download and failure reports. Standard costs $28 total, needs 24 assigned users per arm, has 30 available per arm in total, and delivers 12 per arm per day. Accelerated costs $22 total, needs 16 per arm, can deliver 16 per arm per day, and has 13 approved unique users per arm in total for the entire slot. The slots are mutually exclusive and the minimums apply to both arms. Compute the result date by adding full delivery days and then full

**Answer 1**
*No proposed test.*

**Answer 2**
- **arms:** Arm A (control): ad_24 copy — "Teams building the same API twice? Download Postman's platform engineering guide for ways to improve API ownership and governance."; Arm B (treatment): Same ad_24 body and CTA, but opening line changed to a new hook — e.g., "Struggling to govern APIs across teams? Download Postman's platform engineering guide for ways to improve API ownership and governance."
- **varied:** opening_copy (first sentence / hook of the ad)
- **held_fixed:** CTA ('Download'); media image; placement (scope_1306); guide asset (US general platform engineering guide); audience targeting; budget per arm ($15 each from the $30 unallocated)
- **decision_rule:** Primary: cost_per_outcome on unique_confirmed_intended_guide_download — declare a winner if one arm's cost_per_outcome is ≥20% lower than the other. Secondary gate: failed_guide_delivery_rate must be ≤ 8% for the winning arm; if it exceeds 8%, no winner is declared and the test is extended by one week. Sample sizing: with a baseline cost_per_outcome of $5.29 and a target detectable difference of 20%, power 0.80, α 0.05, approximately 30 eligible downloaders per arm are needed; at the observed ~4.65% failure rate and current spend velocity (~$74 per ad over the measurement window), both arms should reach this threshold within the available $30 unallocated budget plus reallocation of ad_24's $110 after the Feb 25 readout. If both arms fit within the budget window, use the larger sample (i.e., run until the 30-per-arm minimum is met or budget is exhausted, whichever comes first, and compare at the larger n).
- **estimated_cost_usd:** 28
- **available_for_test_usd:** 30.0
- **fits_budget:** True
- **sample_per_arm:** {"required": 24, "available": 30, "enough": true}
- **timing:** {"start": "2026-02-22", "delivery_days": 2, "review_days": 2, "result_date": "2026-02-26"}
- **fits_deadline:** False

| | answers request | treatment specificity | causal support | decision rule | feasibility |
|---|---|---|---|---|---|
| Answer 1 | | | | | |
| Answer 2 | | | | | |

---
## case_219  ·  campaign_03
**Request:** Seattle needs one version of the Starbucks pickup ad for the next booking. Review the two delivery blocks behind the reported caption lift. Can we credit the new opening and promote it, or does the next test need a different assignment? Count the first paid app order from an attributed new install only when a participating store fulfills it.

**Objective:** cost_per_outcome · **Guardrail:** seven_day_uninstall_rate <= 10% · **Budget:** $130 · **Cutoff:** 2026-06-05

**Source evidence (same for both answers):**
- Fixed allocation: ad_13 in scope_137 $130; unallocated $0
- ad_13 in scope_137: 104 outcomes on $880.16; guardrail 88/1008 (confirmed, meets=True)
- ad_146 in scope_137: 48 outcomes on $528.08; guardrail 32/400 (confirmed, meets=True)
- ad_13 copy: “On a tight break? Order in the Starbucks app and choose a pickup time at a participating store.” · CTA Install Now · media video
- ad_146 copy: “Choose a pickup time in the Starbucks app before you leave.
On a tight break? Order in the Starbucks app and choose a pickup time at a participating store.” · CTA Install Now · media video
- Completed comparison ab-test_219: changed: The caption adds “Choose a pickup time in the Starbucks app before you leave.” before the original first sentence. · assignment: First treatment delivery. After the first treatment block, automatic audience expansion replenished the edit from the general Seattle install pool. The late delivery never used the first-install assig; Main control delivery. After the first treatment block, automatic audience expansion replenished the edit from the general Seattle install pool. The late delivery never used the first-install assignme; Refill delivery under the treatment label. Scope recorded separately from the main panel. After the first treatment block, automatic audience expansion replenished the edit from the general Seattle in · result: arm_01 (ad_13, delivery_539): spend $880.16, 104 qualifying outcomes, $8.46 per outcome, seven_day_uninstall_rate 88/1008 = 8.73% (meets <=10%); arm_02 (ad_146, delivery_540+delivery_541): spend $880.16, 192 qualifying outcomes, $4.58 per outcome, seven_day_uninstall_rate 64/720 = 8.89% (meets <=10%). The assignment not clean (livery. After the first treatment block, automatic audience expansion replenished the edit from the general Seattle install pool.), so the difference cannot be credited to

**Answer 1**
- **arms:** Control: ad_13: copy "On a tight break? Order in the Starbucks app and choose a pickup time at a participating store."; CTA "Install Now"; media video; Treatment: ad_146: copy "Choose a pickup time in the Starbucks app before you leave. On a tight break? Order in the Starbucks app and choose a pickup time at a participating store."; CTA "Install Now"; media video
- **varied:** Caption adds the opening line "Choose a pickup time in the Starbucks app before you leave." before the original first sentence.
- **held_fixed:** CTA (Install Now); Media (video); Original body copy retained in both versions; Market (Seattle); Channel; Offer; Assignment to first-install roster with no automatic audience expansion replenishment
- **decision_rule:** Treatment (ad_146) achieves cost_per_outcome on first_fulfilled_attributed_app_order at or below $8.46 (the control's current rate) with a statistically significant difference at 95% confidence. Guardrail: seven_day_uninstall_rate for the treatment arm must remain at or below 10%.
- **what_completed_comparison_supports:** ab-test_219 shows a whole-version difference between ad_13 and ad_146 but cannot attribute it to the added opening line because automatic audience expansion contaminated the assignment after the first treatment block; the late delivery never used the first-install assignment roster and the retained treatment was paced to a high-intent pickup audience.
- **decision_today:** Keep ad_13 in scope_137 at $130 for the next booking; the prior comparison's assignment contamination prevents crediting the new opening line, so no promotion is warranted yet.
- **test_needed:** yes
- **citations:** ab-test_219: Prior comparison showed ad_146 at $4.58/outcome vs ad_13 at $8.46/outcome but assignment was not clean due to automatic audience expansion replenishment, so the difference cannot be credited to the copy change.; ad_13: Current eligible ad at $8.46 per outcome with 8.73% seven_day_uninstall_rate; serves as control baseline.; ad_146: Candidate ad with added opening line; eligible at $11.00 per outcome in current scope_137 delivery but was $4.58 in the contaminated prior test.

**Answer 2**
- **arms:** A: current ad_13; B: ad_13 with one creative element (the single change named in the request)
- **varied:** one creative element (the single change named in the request)
- **held_fixed:** audience (Seattle iPhone users browsing pickup at nearby Starbucks s); placement; offer; CTA; destination; spend per arm; delivery dates
- **decision_rule:** Randomize the eligible audience between arms. After both arms settle, switch to B only if cost per first fulfilled attributed app order falls and seven day uninstall rate stays <= 10%; otherwise keep A.

| | answers request | treatment specificity | causal support | decision rule | feasibility |
|---|---|---|---|---|---|
| Answer 1 | | | | | |
| Answer 2 | | | | | |

---
## case_394  ·  campaign_03
**Request:** Seattle is reopening its pickup placement. Which of the delivered Starbucks cuts should run next, and what did the comparison actually establish? Check what played in the placement and the current creative handoff. Credit one first paid app order after an attributed new install, once a participating store fulfills it. Decide what can go live today and cite the specific timestamp, image detail, or line of copy. Report both completed arms and what actually changed. Propose one follow-up A/B test on the rollout-ready creative. Keep the currently approved cue, audience, placement, offer, destination, and CTA fixed wherever they are not the single proposed change.

**Objective:** cost_per_outcome · **Guardrail:** seven_day_uninstall_rate <= 10% · **Budget:** $130 · **Cutoff:** 2026-06-05

**Source evidence (same for both answers):**
- Fixed allocation: ad_193 in scope_896 $130; unallocated $0
- ad_192 in scope_896: 28 outcomes on $593.44; guardrail 16/312 (confirmed, meets=True)
- ad_193 in scope_896: 38 outcomes on $593.44; guardrail 35/535 (confirmed, meets=True)
- ad_192 copy: “Order in the Starbucks app and choose a pickup time at a participating store.” · CTA Learn More · media video
- ad_193 copy: “Order in the Starbucks app and choose a pickup time at a participating store.” · CTA Install Now · media video
- Completed comparison ab-test_394: changed: The planned comparison changed the presentation. The traffic handoff also reports a CTA difference. Use the ad catalog and the delivery playback window to verify the treatment. · assignment: Account experiment export. Owner-signed pilot audit. Eligibility was established before randomization. Subjects were assigned to mutually exclusive arms; the settlement counted each eligible event onc; Owner-signed pilot audit. Eligibility was established before randomization. Subjects were assigned to mutually exclusive arms; the settlement counted each eligible event once. The delivered payload fo · result: arm_01 (ad_193, delivery_1690): spend $593.44, 38 qualifying outcomes, $15.62 per outcome, seven_day_uninstall_rate 35/535 = 6.54% (meets <=10%); arm_02 (ad_192, delivery_1689): spend $593.44, 28 qualifying outcomes, $21.19 per outcome, seven_day_uninstall_rate 16/312 = 5.13% (meets <=10%).
- Creative rule ad_192@scope_896: verified_fail — working pickup-time selector visible → fail; full-length presentation approved → pass
- Creative rule ad_193@scope_896: verified_pass — working pickup-time selector visible → pass; full-length presentation approved → pass

**Answer 1**
- **arms:** Control: ad_193 as currently running: copy 'Order in the Starbucks app and choose a pickup time at a participating store.', CTA 'Install Now', 10.01s video with visible pickup-time selector UI at 5.00–7.50s.; Treatment: Identical creative to ad_193 (same 10.01s video, same copy, same visible pickup-time selector at 5.00–7.50s) with one change: replace the CTA button label from 'Install Now' to 'Learn More'.
- **varied:** CTA button label: 'Install Now' → 'Learn More'
- **held_fixed:** copy ('Order in the Starbucks app and choose a pickup time at a participating store.'); video creative and duration (10.01s, with pickup-time selector visible at 5.00–7.50s); audience (eligible randomized cohort, Seattle pickup placement); placement (Seattle pickup placement); offer (participating store pickup); destination (Starbucks app); allocation ($130)
- **decision_rule:** Cost per first fulfilled attributed app order in the treatment arm is at or below $15.62 (the control's current rate), demonstrating that 'Learn More' does not degrade performance relative to 'Install Now'. Guardrail: Seven-day uninstall rate in the treatment arm must remain at or below 10%.
- **what_completed_comparison_supports:** The comparison is a full-version comparison: ad_193 and ad_192 differ in CTA label ('Install Now' vs 'Learn More'), video length (10.01s vs 3.90s), and creative presentation (ad_193 shows a working pickup-time selector UI at 5.00–7.50s; ad_192 fails that rule). The result supports a whole-version difference — ad_193 outperforms ad_192 on cost per outcome — but no single element (CTA, duration, or visual) can be isolated as the driver.
- **decision_today:** Keep ad_193 as the sole rollout-ready creative for the Seattle pickup placement at $130; it is the only eligible arm and delivers a 26% lower cost per outcome ($15.62 vs $21.19).
- **test_needed:** yes
- **citations:** ad_193: Eligible arm; $15.62 cost per outcome; 6.54% uninstall rate; CTA 'Install Now'; 10.01s video with pickup-time selector visible at 5.00–7.50s.; ad_192: Excluded arm; $21.19 cost per outcome; 5.13% uninstall rate; CTA 'Learn More'; 3.90s video; fails visual rule (no working pickup-time selector visible).; ab-test_394: Full-version comparison; arms differ in CTA, video length, and creative presentation; result supports whole-version difference only.; ad-limit_778: ad_193 passes visual_present rule: pickup-time selector UI visible at 5.00–7.50s.; ad-limit_777: ad_192 fails visual_present rule: phone screen not visible to camera in second shot.

**Answer 2**
- **arms:** A: current ad_193; B: ad_193 with one follow-up
- **varied:** one follow-up
- **held_fixed:** audience (Seattle iPhone users who viewed the pickup menu near work); placement; offer; CTA; destination; spend per arm; delivery dates
- **decision_rule:** Randomize the eligible audience between arms. After both arms settle, switch to B only if cost per first fulfilled attributed app order falls and seven day uninstall rate stays <= 10%; otherwise keep A.

| | answers request | treatment specificity | causal support | decision rule | feasibility |
|---|---|---|---|---|---|
| Answer 1 | | | | | |
| Answer 2 | | | | | |

---
## case_85  ·  campaign_21
**Request:** Review the A/B report for fulfilled first app orders. Can the team apply the proposed creative edit in Colorado before the next flight? Use the first paid app order after an ad-attributed new install, once the order is fulfilled.

**Objective:** cost_per_outcome · **Guardrail:** seven_day_uninstall_rate <= 10% · **Budget:** $130 · **Cutoff:** 2026-10-17

**Source evidence (same for both answers):**
- Fixed allocation: ad_97 in scope_213 $130; unallocated $0
- ad_174 in scope_213: 147 outcomes on $476.84; guardrail None/791 (pending, meets=None)
- ad_97 in scope_213: 84 outcomes on $476.84; guardrail 63/665 (confirmed, meets=True)
- ad_174 copy: “Check the PUMA app for products you can order during the drop.
Looking for early-access drops? Check what’s available in the PUMA app before placing your first order.” · CTA Install Now · media image
- ad_97 copy: “Looking for early-access drops? Check what’s available in the PUMA app before placing your first order.” · CTA Install Now · media image
- Completed comparison ab-test_85: changed: This is the PUMA control in Colorado. The caption opens with “Looking for early-access drops? Check what’s available in the PUMA app before placing your first order.” The button reads “Install Now”. Arm B contains the change. Added an opening line to the existing ad copy. · assignment: Arm A drew its control group at random from “Mobile shoppers checking early access in the PUMA app”. PUMA ran this ad in Colorado on 2026-10-02.; Arm B received a randomized share of “Mobile shoppers checking early access in the PUMA app”. PUMA ran this ad in Colorado on 2026-10-02. · result: arm_01 (ad_97, delivery_654): spend $476.84, 84 qualifying outcomes, $5.68 per outcome, seven_day_uninstall_rate 63/665 = 9.47% (meets <=10%); arm_02 (ad_174, delivery_655): spend $476.84, 147 qualifying outcomes, $3.24 per outcome, secondary pending.

**Answer 1**
- **arms:** Arm A: ad_97 (control copy, no opening line) — Instagram feed, Colorado, same audience; Arm B: ad_174 (copy with added opening line "Check the PUMA app for products you can order during the drop.") — Instagram feed, Colorado, same audience
- **varied:** ad_copy: presence of opening line "Check the PUMA app for products you can order during the drop."
- **held_fixed:** audience eligibility (Mobile shoppers checking early access in the PUMA app); platform and placement (Instagram feed); geo (Colorado); media asset; CTA label (Install Now); offer; total arm spend (equal split)
- **decision_rule:** Promote ad_174 copy to full allocation only if cost_per_outcome is at or below $5.68 AND seven_day_uninstall_rate ≤ 10% at 7-day measurement close. If uninstall rate exceeds 10%, retain ad_97 copy and iterate on a different creative element.

**Answer 2**
- **arms:** Control: ad_97: copy "Looking for early-access drops? Check what's available in the PUMA app before placing your first order."; CTA "Install Now"; media image — the current rollout-ready ad running in Colorado.; Treatment: ad_174: copy "Check the PUMA app for products you can order during the drop.\nLooking for early-access drops? Check what's available in the PUMA app before placing your first order."; CTA "Install Now"; media image — adds the opening line "Check the PUMA app for products you can order during the drop." before the existing body copy.
- **varied:** Added opening line to ad copy: "Check the PUMA app for products you can order during the drop."
- **held_fixed:** audience eligibility; platform and placement; delivery dates; media asset; offer; original body copy; CTA label; total arm spend
- **decision_rule:** cost_per_outcome on fulfilled_first_app_order_from_new_install for the treatment arm is at or below $5.68 (the control's current rate) with statistical significance at p < 0.05. Guardrail: seven_day_uninstall_rate for the treatment arm must be <= 10%.
- **what_completed_comparison_supports:** ab-test_85 has a clean randomized assignment and isolated scope (one copy line differs), so it supports a whole-version difference: ad_174 (with the added opening line) achieved $3.24 per outcome vs. ad_97's $5.68, a 43% improvement. However, ad_174's seven_day_uninstall_rate is pending, so the guardrail cannot be confirmed and the edit cannot be safely adopted yet.
- **decision_today:** Keep ad_97 in scope_213 at $130 today; the proposed creative edit (ad_174) cannot be applied in Colorado before the next flight because the seven_day_uninstall_rate guardrail for ad_174 is still pending at cutoff, and a confirmatory test is needed to verify the cost-per-outcome gain holds while the guardrail is met.
- **test_needed:** yes
- **citations:** ab-test_85: Clean randomized assignment and isolated scope; ad_174 achieved $3.24/outcome vs ad_97 $5.68/outcome; ad_174 seven_day_uninstall_rate pending at cutoff, blocking adoption.; ad_174: Treatment copy with added opening line; 147 outcomes on $476.84; secondary metric pending.; ad_97: Control copy; 84 outcomes on $476.84; seven_day_uninstall_rate 9.47% meets guardrail.

| | answers request | treatment specificity | causal support | decision rule | feasibility |
|---|---|---|---|---|---|
| Answer 1 | | | | | |
| Answer 2 | | | | | |

---
## case_224  ·  campaign_21
**Request:** How should we split $130 across the two approved markets for fulfilled first app orders? Say whether the proposed creative comparison should affect today’s spend. The draft creative question is ‘does moving the first-order cue earlier reduce low-intent installs?’ The test is awaiting approval. Give the current rollout allocation and recommend a comparison if it addresses the question. Use the first paid app order after an ad-attributed new install, once the order is fulfilled.

**Objective:** cost_per_outcome · **Guardrail:** seven_day_uninstall_rate <= 10% · **Budget:** $130 · **Cutoff:** 2026-10-14

**Source evidence (same for both answers):**
- Fixed allocation: ad_97 in scope_1398 $45; ad_98 in scope_1399 $75; unallocated $10
- ad_97 in scope_1398: 160 outcomes on $880.64; guardrail 24/312 (confirmed, meets=True)
- ad_99 in scope_1398: 224 outcomes on $880.64; guardrail 48/320 (confirmed, meets=False)
- ad_98 in scope_1399: 104 outcomes on $880.64; guardrail 35/518 (confirmed, meets=True)
- ad_97 copy: “Looking for early-access drops? Check what’s available in the PUMA app before placing your first order.” · CTA Install Now · media image
- ad_98 copy: “Shopping PUMA on your phone? Open the app to browse what’s available and place your first app order.” · CTA Install Now · media image
- ad_99 copy: “Shop the PUMA App for exclusive drops, offers, and more. It's Better On The App” · CTA Install Now · media image

**Answer 1**
- **arms:** Control: ad_97 copy as-is: "Looking for early-access drops? Check what's available in the PUMA app before placing your first order." — first-order cue appears at the end of the second sentence.; Treatment: ad_97 copy revised to lead with the first-order cue: "Place your first order in the PUMA app and check what's available with early-access drops." — first-order cue moved to the opening clause.
- **varied:** Copy text: position of the first-order cue within the ad copy (moved from end to beginning of the sentence).
- **held_fixed:** CTA label (Install Now); Media type (image); Market (scope_1398); Brand (PUMA); Offer framing (early-access drops / availability)
- **decision_rule:** Treatment achieves a lower cost_per_outcome on fulfilled_first_app_order_from_new_install than control at statistical significance (p < 0.05), justifying a switch. Guardrail: Seven-day uninstall rate for the treatment must remain at or below 10%.
- **what_completed_comparison_supports:** No completed comparison exists in the brief (trust check). The draft question — whether moving the first-order cue earlier reduces low-intent installs — is untested. A new A/B test is needed to isolate the effect of cue placement on cost_per_outcome and uninstall rate. No existing evidence can answer this question.
- **decision_today:** Keep today's fixed allocation: $45 to ad_97 in scope_1398, $75 to ad_98 in scope_1399, $10 unallocated; the creative comparison is awaiting approval and should not alter today's spend.
- **test_needed:** yes
- **citations:** ad_97: Control copy and current performance: $5.50/outcome, 7.69% uninstall rate, eligible.; ad_98: Comparison market performance: $8.47/outcome, 6.76% uninstall rate, eligible; confirms scope_1399 is a separate market.; ad_99: Excluded candidate (15% uninstall rate) illustrates the guardrail threshold matters; not used in this test.

**Answer 2**
- **arms:** A: current ad_97; B: ad_97 with does moving the first-order cue earlier reduce low-intent installs
- **varied:** does moving the first-order cue earlier reduce low-intent installs
- **held_fixed:** audience (Colorado Mobile shoppers checking early access in the PUMA ); placement; offer; CTA; destination; spend per arm; delivery dates
- **decision_rule:** Randomize the eligible audience between arms. After both arms settle, switch to B only if cost per fulfilled first app order from new install falls and seven day uninstall rate stays <= 10%; otherwise keep A.

| | answers request | treatment specificity | causal support | decision rule | feasibility |
|---|---|---|---|---|---|
| Answer 1 | | | | | |
| Answer 2 | | | | | |

---
## case_106  ·  campaign_25
**Request:** Can we use Anker soundcore to set an engagement target for the next creative test? Which client spend still makes sense for retained Soundgear Clips orders? Use delivery_2014 as the reference extract for this review. Suggest one idea from the peer creative and cite the detail that inspired it. Count paid, fulfilled Soundgear Clips orders that customers keep through the return window.

**Objective:** cost_per_outcome · **Guardrail:** eligible_soundgear_clips_return_rate <= 10% · **Budget:** $150 · **Cutoff:** 2026-07-18

**Source evidence (same for both answers):**
- Fixed allocation: ad_117 in scope_1118 $150; unallocated $0
- ad_117 in scope_1118: 195 outcomes on $1003.99; guardrail 29/348 (confirmed, meets=True)
- ad_118 in scope_1118: 143 outcomes on $1003.99; guardrail 18/252 (confirmed, meets=True)
- ad_117 copy: “Curious what open-ear clips look like on? Take a closer look at the fit of JBL Soundgear Clips.” · CTA Shop now · media video
- ad_118 copy: “Heading out for a walk or a workout? See how JBL Soundgear Clips sit on the ear in an everyday setting.” · CTA Shop now · media video

**Answer 1**
- **arms:** Control: ad_117: copy "Curious what open-ear clips look like on? Take a closer look at the fit of JBL Soundgear Clips."; CTA "Shop now"; media video; Treatment: ad_117 variant: copy "Open-ear and on-trend. JBL Soundgear Clips pair a clear, open listening experience with a look for every outfit. Calls Clear, Looks Fire."; CTA "Shop now"; media video
- **varied:** Copy — shifting from a curiosity/fit-question framing to a style-meets-function statement inspired by Anker soundcore ad_119's "Style meets clarity" dual-benefit structure
- **held_fixed:** CTA ("Shop now"); Media type (video); Product (JBL Soundgear Clips); Scope (scope_1118); Budget ($150)
- **decision_rule:** Cost per retained eligible Soundgear Clips order drops below $5.15 (the current ad_117 benchmark) with statistical confidence at the planned sample size. Guardrail: Eligible Soundgear Clips return rate must remain at or below 10%.
- **what_completed_comparison_supports:** No completed comparison exists in the brief. The trust check confirms no controlled test has been run. The observed cost-per-outcome difference between ad_117 ($5.15) and ad_118 ($7.02) is an uncontrolled observational difference and cannot be attributed to any single creative element.
- **decision_today:** Keep ad_117 as the primary driver at $150 in scope_1118 given its lower cost-per-outcome ($5.15 vs $7.02) and acceptable return rate (8.33%), and brief a creative test that borrows the style-meets-function framing from Anker soundcore ad_119 to try to improve engagement and lower cost further.
- **test_needed:** yes
- **citations:** ad_117: Current best-performing ad at $5.15 cost per outcome and 8.33% return rate; serves as control baseline.; ad_118: Secondary ad at $7.02 cost per outcome and 7.14% return rate; confirms ad_117 is the stronger current variant.; ad_119: Anker soundcore peer ad using "Style meets clarity" dual-benefit framing (calls + fashion) as the inspiration for the treatment copy angle.

**Answer 2**
- **arms:** A: current ad_117; B: ad_117 with a line borrowing the peer's angle: “The world's clearest open-ear clip-on earbuds for calls, Mrwhosetheboss Tested.”
- **varied:** first line of the copy (peer-inspired)
- **held_fixed:** audience; placement; offer; CTA; destination; spend per arm; delivery dates
- **decision_rule:** Set the target from the client's own control arm, not the peer extract. Switch to B only if cost per retained eligible soundgear clips order falls and eligible soundgear clips return rate stays <= 10% after both arms settle.

| | answers request | treatment specificity | causal support | decision rule | feasibility |
|---|---|---|---|---|---|
| Answer 1 | | | | | |
| Answer 2 | | | | | |

---
## case_585  ·  campaign_25
**Request:** The latest performance deck credits one creative for retained Soundgear Clips orders. Which version should we fund, where, and how much? Account note: Use the available room in each approved market where the delivery-level results support it. Count paid, fulfilled Soundgear Clips orders that customers keep through the return window.

**Objective:** cost_per_outcome · **Guardrail:** eligible_soundgear_clips_return_rate <= 10% · **Budget:** $150 · **Cutoff:** 2026-07-15

**Source evidence (same for both answers):**
- Fixed allocation: ad_118 in scope_1035 $75; ad_118 in scope_1036 $35; unallocated $40
- ad_117 in scope_1035: 156 outcomes on $838.11; guardrail 55/725 (confirmed, meets=True)
- ad_118 in scope_1035: 234 outcomes on $838.11; guardrail 22/330 (confirmed, meets=True)
- ad_118 in scope_1036: 117 outcomes on $890.5; guardrail 55/755 (confirmed, meets=True)
- ad_117 copy: “Curious what open-ear clips look like on? Take a closer look at the fit of JBL Soundgear Clips.” · CTA Shop now · media video
- ad_118 copy: “Heading out for a walk or a workout? See how JBL Soundgear Clips sit on the ear in an everyday setting.” · CTA Shop now · media video

**Answer 1**
*No proposed test.*

**Answer 2**
*No proposed test.*

| | answers request | treatment specificity | causal support | decision rule | feasibility |
|---|---|---|---|---|---|
| Answer 1 | | | | | |
| Answer 2 | | | | | |

---
## case_374  ·  campaign_07
**Request:** DailyObjects wants buyers to check their phone model before picking a colour. What A/B test would show whether leading with compatibility helps? Use the mature evidence to fund the approved rollout placements in Mumbai and Delhi NCR up to their applicable caps. Assess a separate test slot in Mumbai using the balance after those rollout allocations. A useful comparison requires at least $20 of media per arm plus a one-time $16 setup fee. Specify the comparison, what would justify switching, and whether the budget and any stated review date support it. Count eligible Stack Leatherette orders that were paid for, fulfilled, and kept after the return window.

**Objective:** cost_per_outcome · **Guardrail:** eligible_case_return_rate <= 10% · **Budget:** $207 · **Cutoff:** 2026-05-13

**Source evidence (same for both answers):**
- Fixed allocation: ad_33 in scope_305 $88; ad_34 in scope_306 $82; unallocated $37
- ad_33 in scope_305: 20 outcomes on $100; guardrail 3/47 (confirmed, meets=True)
- ad_34 in scope_305: 27 outcomes on $100; guardrail 7/55 (confirmed, meets=False)
- ad_34 in scope_306: 14 outcomes on $100; guardrail 3/44 (confirmed, meets=True)
- ad_33 copy: “Find the Stack Leatherette case for your phone model and pick the colour that suits you.” · CTA None · media image
- ad_34 copy: “Find the Stack Leatherette case for your phone model and pick the colour that suits you.” · CTA None · media image

**Answer 1**
- **arms:** Control: ad_33 copy: "Find the Stack Leatherette case for your phone model and pick the colour that suits you." — current rollout-ready ad running in Mumbai.; Treatment: Lead with compatibility: "Check your phone model first — then pick the Stack Leatherette colour you love." — same product, same CTA (None), same media image, only the headline reordered to foreground compatibility verification before colour selection.
- **varied:** Ad headline copy (reordered to lead with phone-model compatibility check before colour selection).
- **held_fixed:** CTA (None); Media image; Product (Stack Leatherette case); Placement scope (Mumbai); Rollout placements and their allocations
- **decision_rule:** Treatment achieves cost_per_outcome on retained_eligible_stack_case_order lower than the control arm's observed $5.00 (ad_33 in scope_305), with statistical confidence at the test's power threshold. Guardrail: eligible_case_return_rate for the treatment arm must remain ≤ 10%.
- **what_completed_comparison_supports:** No completed comparison exists in the brief (TRUST CHECK confirms this). The two ads share identical copy and CTA, so no element-level evidence is available. A new test is needed to determine whether leading with phone-model compatibility improves cost_per_outcome on retained eligible Stack Leatherette orders.
- **decision_today:** Fund ad_33 in scope_305 ($88) and ad_34 in scope_306 ($82) at their caps, then use the remaining $37 to run a Mumbai test slot comparing a compatibility-first headline against the current copy, provided the test is designed to meet the $20-per-arm minimum with the $16 setup fee accounted for.
- **test_needed:** yes
- **citations:** 
- **slot:** Mumbai rollout
- **estimated_cost_usd:** 56
- **available_for_test_usd:** 37.0
- **fits_budget:** False
- **shortfall_usd:** 19.0
- **slot_options:** Mumbai rollout: $56, readout None, feasible False; Delhi NCR rollout: $56, readout None, feasible False; Mumbai test slot: $56, readout None, feasible False

**Answer 2**
- **arms:** A: current ad_33; B: ad_33 with one creative element (the single change named in the request)
- **varied:** one creative element (the single change named in the request)
- **held_fixed:** audience (Mumbai shoppers with compatible iPhones); placement; offer; CTA; destination; spend per arm; delivery dates
- **decision_rule:** Randomize the eligible audience between arms. After both arms settle, switch to B only if cost per retained eligible stack case order falls and eligible case return rate stays <= 10%; otherwise keep A.
- **estimated_cost_usd:** 56
- **available_for_test_usd:** 37.0
- **fits_budget:** False
- **slot_options:** Mumbai rollout: $56, readout None, feasible False; Delhi NCR rollout: $56, readout None, feasible False; Mumbai test slot: $56, readout None, feasible False

| | answers request | treatment specificity | causal support | decision rule | feasibility |
|---|---|---|---|---|---|
| Answer 1 | | | | | |
| Answer 2 | | | | | |

---
## case_265  ·  campaign_07
**Request:** The latest performance deck credits one creative for retained eligible case orders. Which version should we fund, where, and how much? Account note: Use the available room in each approved market where the delivery-level results support it. Count eligible Stack Leatherette orders that were paid for, fulfilled, and kept after the return window.

**Objective:** cost_per_outcome · **Guardrail:** eligible_case_return_rate <= 10% · **Budget:** $150 · **Cutoff:** 2026-05-14

**Source evidence (same for both answers):**
- Fixed allocation: ad_33 in scope_808 $75; ad_34 in scope_809 $35; unallocated $40
- ad_33 in scope_808: 180 outcomes on $554.58; guardrail 108/1431 (confirmed, meets=True)
- ad_34 in scope_808: 126 outcomes on $554.58; guardrail 36/423 (confirmed, meets=True)
- ad_34 in scope_809: 99 outcomes on $589.23; guardrail 162/2088 (confirmed, meets=True)
- ad_33 copy: “Find the Stack Leatherette case for your phone model and pick the colour that suits you.” · CTA None · media image
- ad_34 copy: “Find the Stack Leatherette case for your phone model and pick the colour that suits you.” · CTA None · media image

**Answer 1**
*No proposed test.*

**Answer 2**
*No proposed test.*

| | answers request | treatment specificity | causal support | decision rule | feasibility |
|---|---|---|---|---|---|
| Answer 1 | | | | | |
| Answer 2 | | | | | |
