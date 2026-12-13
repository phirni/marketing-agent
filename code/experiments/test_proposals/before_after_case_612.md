# Before and after: case_612 (AT&T Dallas–Fort Worth)

Request: design a useful next test on the rollout-ready creative, keeping the approved cue, audience, placement, offer, destination and CTA fixed.

## Before (candidate v2, template path)

- Arms: ['A: current ad_197', 'B: ad_197 with useful next']
- Varied: ['useful next']
- Decision rule: Randomize the eligible audience between arms. After both arms settle, switch to B only if cost per four distinct lines active and ports complete falls and number transfer failure rate stays <= 10%; otherwise keep A.

The template wrote a placeholder ("useful next"), so no buyer could run it, and Qwen never saw the case.

## After (B2, structured treatment)

- arms: Control: ad_197 as currently running: video with CTA 'Shop Now', copy 'Check which of your household's unlocked phones qualify before transferring four lines.', played window 7.20–11.60s, on-screen text '$25 mo per line' visible at 7.70s and 'for 4 lines' visible at 8.20s.; Treatment: ad_197 with one change: replace the first sentence of the caption copy from 'Check which of your household's unlocked phones qualify before transferring four lines.' to 'Four lines. One simple switch — check which unlocked phones qualify.' All other elements (CTA 'Shop Now', video creative, on-screen text, played window, offer, destination, audience, placement) remain identical to the control.
- varied: The first sentence of the caption copy
- held_fixed: CTA label ('Shop Now'); video creative and on-screen text ('$25 mo per line' at 7.70s, 'for 4 lines' at 8.20s); played window (7.20–11.60s); audience (eligible randomized DFW cohort); placement (scope_1371); offer terms (credit after four eligible lines active and required transfers finish within seven days of ad click); destination; delivery dates
- decision_rule: cost_per_outcome on four_distinct_lines_active_and_ports_complete is at least 10% lower in the treatment arm than in the control arm, with statistical significance at p < 0.05. Guardrail: number_transfer_failure_rate ≤ 10% in both arms.
- what_completed_comparison_supports: The full-version comparison (ab-test_612) supports that ad_197 as a whole outperforms ad_196 on cost_per_outcome ($23.07 vs. $31.57) and both arms meet the transfer-failure guardrail (6.45% and 7.35%, both ≤10%). Because the arms differ in CTA label ('Shop Now' vs. 'Learn More') and in played window (7.20–11.60s vs. 1.70–5.40s), no single element can be credited; the per-element driver of the cost advantage remains unsettled.
- decision_today: Today's allocation (fixed): ad_197 in scope_1371 $145; $0 unallocated. Reserve the full $145 on ad_197 in scope_1371; it is the only eligible creative and delivered $23.07 per outcome vs. $31.57 for ad_196 (which fails creative rules). The completed comparison is a full-version result (CTA and played window both differ), so the per-element driver is unsettled — a follow-up test isolating one element on the rollout-ready creative is warranted.

Python checks behind it: the completed comparison is a full-version comparison (different played windows and CTAs), so no single element is credited; the approved price and four-line cue and the Shop Now CTA are kept; one change only; no ungrounded promises.
