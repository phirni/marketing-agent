# Audit of empty creative recommendations and missing test proposals (final-v1)

The final-v1 evaluator warned whenever a question mentioned 'creative', 'image', 'copy', 'video' (creative field) or 'test'
(test field). That heuristic over-counts: 'Which creative earns the next $X' asks which ad to fund, and 'test drive' /
'test-mode checkout' are outcome names. Each request family behind a warning was read and classified; the rules are in
`requirements_audit.py` and are now used by the evaluator.

- Creative warnings in final-v1: **189** → genuinely required: **53**
- Test warnings in final-v1: **48** → genuinely required: **23**
- Across all 500 requests: creative recommendations genuinely required in **128**, of which final-v1 left **53** empty; a test genuinely required in **132**, of which final-v1 lacked **23**.

## Request families by verdict

| family (first words) | warned cases | field | genuinely required? |
|---|---|---|---|
| Which creative earns the next $N when the client is optimizing for … (e.g. case_38) | 36 | creative | no |
| The account team credits a single creative edit for the improvement in … (e.g. case_41) | 30 | creative | yes |
| The client asks whether to revise the next creative after a disappointing … (e.g. case_55) | 20 | creative | no |
| The client has $N left. How many dollars can go into next … (e.g. case_82) | 18 | creative | no |
| How should we split $N across the two approved markets for retained … (e.g. case_100) | 6 | creative | no |
| How should we split $N across the two approved markets for fulfilled … (e.g. case_224) | 6 | creative | no |
| The latest performance deck credits one creative for net contribution from retained … (e.g. case_150) | 4 | creative | no |
| The latest performance deck credits one creative for fulfilled first app orders. … (e.g. case_37) | 2 | creative | no |
| Review the A/B report for fulfilled first app orders. Can the team … (e.g. case_85) | 2 | creative | yes |
| Review the A/B report for retained eligible case orders. Can the team … (e.g. case_89) | 2 | creative | yes |
| Review the A/B report for net fulfilled featured Apple units. Can the … (e.g. case_128) | 2 | creative | yes |
| The latest performance deck credits one creative for net fulfilled featured Apple … (e.g. case_156) | 2 | creative | no |
| IKEA has $N left for eligible New York City anchoring kit requests. … (e.g. case_164) | 2 | creative | no |
| Review the A/B report for fulfilled first grocery orders. Can the team … (e.g. case_196) | 2 | creative | yes |
| The latest performance deck credits one creative for retained FoldN switcher orders. … (e.g. case_201) | 2 | creative | no |
| How should we split $N across the two approved markets for eligible … (e.g. case_205) | 2 | creative | no |
| Seattle needs one version of the Starbucks pickup ad for the next … (e.g. case_219) | 2 | creative | yes |
| Review the A/B report for net contribution from retained eligible playsets. Can … (e.g. case_222) | 2 | creative | yes |
| Review the A/B report for retained orders containing a featured Creme Bar. … (e.g. case_251) | 2 | creative | yes |
| The latest performance deck credits one creative for first paid delivered eligible … (e.g. case_256) | 2 | creative | no |
| The latest performance deck credits one creative for first completed assigned test-mode … (e.g. case_258) | 2 | creative | no |
| The latest performance deck credits one creative for verified eligible kit requests. … (e.g. case_261) | 2 | creative | no |
| The latest performance deck credits one creative for retained eligible case orders. … (e.g. case_265) | 2 | creative | no |
| The latest performance deck credits one creative for attended qualified demos. Which … (e.g. case_266) | 2 | creative | no |
| Build tomorrow’s Starbucks rollout to maximize expected first fulfilled app orders with … (e.g. case_293) | 2 | creative | no |
| Review the A/B report for retained Soundgear Clips orders. Can the team … (e.g. case_302) | 2 | creative | yes |
| How should we split $N across the two approved markets for first … (e.g. case_319) | 2 | creative | no |
| The latest performance deck credits one creative for confirmed free-gift claims. Which … (e.g. case_330) | 2 | creative | no |
| For the Northeast GitHub exercise, reconstruct the opening-line experiment before we assign … (e.g. case_355) | 2 | creative | no |
| The latest performance deck credits one creative for unique confirmed AI factory … (e.g. case_396) | 2 | creative | no |
| Review the A/B report for net contribution from retained Coastal Collection orders. … (e.g. case_399) | 2 | creative | yes |
| Review the A/B report for fulfilled featured multipack orders. Can the team … (e.g. case_415) | 2 | creative | yes |
| The latest performance deck credits one creative for fulfilled featured multipack orders. … (e.g. case_430) | 2 | creative | no |
| The latest performance deck credits one creative for retained eligible Air Monarch … (e.g. case_463) | 2 | creative | no |
| The latest performance deck credits one creative for retained Soundgear Clips orders. … (e.g. case_505) | 2 | creative | no |
| The latest performance deck credits one creative for households with four active … (e.g. case_546) | 2 | creative | no |
| The latest performance deck credits one creative for eligible attributed first app … (e.g. case_552) | 2 | creative | no |
| The Panchvati, Nashik Amul parlour needs a rollout decision. Both arms use … (e.g. case_638) | 2 | creative | yes |
| Stripe must commit today’s budget for the US Eastern Payment Link rollout. … (e.g. case_642) | 2 | creative | no |
| Approve the next IKEA bookings in New York City and Chicago, then … (e.g. case_88) | 1 | creative | no |
| Cadbury’s Secret Santa team wants to try an earlier prompt to find … (e.g. case_138) | 1 | creative | no |
| The Renault dealer group needs a brief for one new still-image ad … (e.g. case_275) | 1 | creative | yes |
| Which GitHub creative can we extend for developers in the Northeast? The … (e.g. case_358) | 1 | creative | no |
| Can the Postman team run a meaningful opening-copy test by the February … (e.g. case_459) | 1 | creative | no |
| Which creative earns the next $N when the client is optimizing for … (e.g. case_226) | 6 | test | no |
| The account team credits a single creative edit for the improvement in … (e.g. case_80) | 4 | test | no |
| Review the A/B report for fulfilled first app orders. Can the team … (e.g. case_85) | 2 | test | yes |
| Review the A/B report for retained eligible case orders. Can the team … (e.g. case_89) | 2 | test | yes |
| Review the A/B report for net fulfilled featured Apple units. Can the … (e.g. case_128) | 2 | test | yes |
| California has a proposed change to the Nike size message. Use the … (e.g. case_161) | 2 | test | yes |
| Review the A/B report for fulfilled first grocery orders. Can the team … (e.g. case_196) | 2 | test | yes |
| Review the A/B report for net contribution from retained eligible playsets. Can … (e.g. case_222) | 2 | test | yes |
| Review the A/B report for retained orders containing a featured Creme Bar. … (e.g. case_251) | 2 | test | yes |
| The latest performance deck credits one creative for first completed assigned test-mode … (e.g. case_258) | 2 | test | no |
| Review the A/B report for retained Soundgear Clips orders. Can the team … (e.g. case_302) | 2 | test | yes |
| Review the A/B report for net contribution from retained Coastal Collection orders. … (e.g. case_399) | 2 | test | yes |
| Review the A/B report for fulfilled featured multipack orders. Can the team … (e.g. case_415) | 2 | test | yes |
| Which additional spend can we actually use for attended eligible Kangoo E-Tech … (e.g. case_488) | 2 | test | no |
| The Panchvati, Nashik Amul parlour needs a rollout decision. Both arms use … (e.g. case_638) | 2 | test | no |
| Stripe must commit today’s budget for the US Eastern Payment Link rollout. … (e.g. case_642) | 2 | test | no |
| IKEA wants a New York City test that surfaces the eligible dresser … (e.g. case_50) | 1 | test | yes |
| Approve the next IKEA bookings in New York City and Chicago, then … (e.g. case_88) | 1 | test | yes |
| Finance wants to reserve the Northeast Ramp follow-up before the review closes. … (e.g. case_103) | 1 | test | no |
| The Renault dealer group needs a brief for one new still-image ad … (e.g. case_275) | 1 | test | no |
| Stripe needs one US Eastern Payment Link booking. Require a clean live-mode … (e.g. case_382) | 1 | test | no |
| Before releasing the US Eastern Stripe budget, confirm whether either ad clears … (e.g. case_429) | 1 | test | no |
| Postman needs its US general-guide rollout and an A/B design for a … (e.g. case_433) | 1 | test | no |
| Can the Postman team run a meaningful opening-copy test by the February … (e.g. case_459) | 1 | test | yes |
| The Renault dealer group wants more attended test drives in Greater London. … (e.g. case_586) | 1 | test | no |
| We need to book the Renault dealer-calendar placement in Greater London today. … (e.g. case_625) | 1 | test | no |
