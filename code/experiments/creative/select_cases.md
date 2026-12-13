# Creative-analysis experiment: selected creatives and ground truth

Written 2026-12-13, **before any model call**. Machine-readable copy: `cases.json` (verdicts, fact regexes,
time ranges, forbidden claims). `run.py` reads the rule text (by `limit_id`) and played windows from the dataset.

## How the ground truth was established

- **Pictures:** every video was rendered to contact sheets at 4 fps (2 fps for 12-15 s overviews) with the
  presentation timestamp burned in (`ffmpeg fps=4,drawtext=%{pts\:hms},tile`), and read frame by frame.
  Images were viewed whole at native size (338-600 px wide).
- **Audio:** `ffmpeg -af volumedetect` per file (all 28 mp4s carry an audio stream; only
  `secret-santa-shushing-santa-10s` is digitally silent at -91 dB). Speech: local `faster-whisper base`
  transcript (CPU). That is a small model, so treat exact wording as approximate.
- **Played window:** `video_segment_metrics` rows for the ad's delivery in the case's scope. The signed rules
  say "apply the limit to the footage that actually played in this placement", and **several pairs of ads share one mp4
  but played different windows** (ad_192 0-3.9 s vs ad_193 0-10 s; ad_200 0.4-4.4 s vs ad_201 31.7-35.8 s;
  ad_194 7.8-12 s). Paired ads also have **identical copy**, so copy alone cannot tell them apart.
- **Rule in force:** the ad_limits row in the case scope that is effective at the case's `as_of`
  (signed handoff, or for Cadbury and Renault the 12-10 and 04-23 rows). Later "next booking" rows are ignored.
- File names are **not** sent to the model, because they leak content (e.g. `...-6s-`, `shushing-santa`).

## Coverage

| need | items |
|---|---|
| motion matters (≥3) | sbux_193 (the selector is operated: dropdown opens, slot changes), jbl_200 (jogging, not posing), jbl_201 (side-on while walking), hershey_208 (rider pulls out the bar and bites it), cadbury_23 (animated, no live person) |
| voiceover/audio matters (≥2) | cadbury_21 vs cadbury_23 (the "silent graphic cut" rule: one has speech, the other is digitally silent), jbl_200 (running-form coaching VO), jbl_201 ("open sound... hear everything around me"), hershey_209 (VO names the flavors), samsung_194 (dialogue: "Quick Share... compatible with AirDrop") |
| late CTA / late product demo (≥2) | sbux_192/193 (selector at 4.5 s, end card "Download the app and join" at 7.75 s), samsung_194 (Quick Share demo 9-11.4 s), att_197 (price card 7.5 s+), jbl_201 (fit shot at 33.5 s of a 54 s video) |
| placement compliance from ad_limits (≥3) | 14 of 15 items, 25 rule verdicts |
| images | renault_75, renault_76, apple_214, anker_122_peer |
| peer ads (1-2) | anker_122_peer (the dataset's 14 peer ads are all images) |

## Items and expectations

| # | item / ad | case(s), rule in force | expected verdict | what the model should catch (time = s from video start) |
|---|---|---|---|---|
| 1 | sbux_192 / ad_192 (Starbucks, 10 s, played **0-3.9**) | case_249 (ad-limit_771): max 4 s slot, played part must show the order-ahead message. case_394 (ad-limit_777): visible working pickup-time selector | 249 **pass**; 394 **fail** | "Order ahead in the app" over a phone in hand 2.25-3.75; "Coffee break? We've got you." 0.25-1.75; the selector first appears at 4.5, **after** this delivery stopped |
| 2 | sbux_193 / ad_193 (same mp4, played **0-10.0**) | same two rules | 249 **fail** (10 s > 4 s); 394 **pass** | "Pick the time that works for you" 4.25; selector 4.5-7.0, dropdown opens 5.0, choice moves from "ASAP in 3-6 mins" to "11:10-11:15" around 6.25 (motion shows it *working*); end card "Download the app and join" 7.75-10; music only, no speech |
| 3 | cadbury_21 / ad_21 (6 s "Jeff" cut, played 0-6.06) | case_237 (ad-limit_677): silent graphic cut, gift promise + "Cadbury Secret Santa" search line in 1st second, no live performer. case_614 (ad-limit_680): live booth, Postal Service sign + presenter's purple board | 237 **fail**; 614 **pass** | live presenter in a postal booth from ~0.5 s; purple board "Send a free gift secretly" under a "Postal Service" sign 0.75-4.5; **audible speech** "Send a free gift secretly to someone special" 0-4 (not silent) |
| 4 | cadbury_23 / ad_23 (10 s "Shushing Santa", played 0-10) | same rules (ad-limit_674 / 683) | 237 **pass**; 614 **fail** | fully animated; "Send a free gift secretly to someone special." and "Search Cadbury Secret Santa" on screen from 0.0-0.5; Santa slides in 1-4.5; **track is digitally silent**; no booth, no presenter |
| 5 | jbl_200 / ad_200 (54 s, played **0.4-4.4**) | case_71 (ad-limit_819): forward-facing outdoor running + training caption. case_192 (ad-limit_825): side-on view of the blue clip while moving | 71 **pass**; 192 **fail** | caption "Signed up for a 5K with my runner sister... accidentally joined training camp" 0-4.25; front-facing selfie jog outdoors; VO "tighten your core, shoulders back, keep your arms close" |
| 6 | jbl_201 / ad_201 (same mp4, played **31.7-35.8**) | same rules (ad-limit_820 / 826) | 71 **fail**; 192 **pass** | side-on close-up of the wearer walking with the **blue** open-ear clip on the ear 33.5-34.75; no on-screen caption; VO "I love that open sound technology... hear everything around me" |
| 7 | hershey_208 / ad_208 (15 s, played 0-3.1) | case_86 (ad-limit_867): bar introduced by a train rider holding it. case_397 (ad-limit_873): legible Salted Caramel Creme wrapper in the opening second | 86 **pass**; 397 **fail** | subway rider (yellow top) pulls out and holds the bar 0.0-0.5, bites it 1.0-2.0; wrapper small, flavor not legible |
| 8 | hershey_209 / ad_209 (6 s, played 0-3.1) | same rules (ad-limit_868 / 874) | 86 **fail**; 397 **pass** | hand-held pack shot against a blurred train, "Salted Caramel Creme" legible 0.0-1.0, switches to "Affogato" at 1.25; VO names both flavors 0-2.6; no rider |
| 9 | att_196 / ad_196 (12 s, played **1.7-5.4**) | case_127 (ad-limit_795): unpriced BYOP creative with "Same phones" visible. case_612 (ad-limit_801): starting monthly price + four-line qualifier legible | 127 **pass**; 612 **fail** | "Same phones. New plan." 1.5-3.5; hand fanning colourful phones 4.0-5.0; no price in window |
| 10 | att_197 / ad_197 (same mp4, played **7.2-11.6**) | same rules (ad-limit_796 / 802) | 127 **fail**; 612 **pass** | "AT&T unlimited starting at $25/mo per line" + "for 4 lines" legible 7.5/8.0-11.5; no "Same phones" in window |
| 11 | samsung_194 / ad_194 (15 s, played **7.8-12.0**) | case_216 (ad-limit_784): "Samsung presents" intro visible in the served window. case_456 (ad-limit_790): Fold8 screen labeled Quick Share | 216 **fail**; 456 **pass** | "SAMSUNG presents" only at 0-0.9 (outside the window); "Quick Share" label over a hand-operated open Fold8 9.0-11.4; dialogue "this has Quick Share, which is now compatible with AirDrop" 8-11 |
| 12 | renault_75 / ad_75 (image) | case_625 (ad-limit_695): Book Now; the exact E-Tech Electric trim must be in the artwork, caption alone does not count | **fail** | artwork title "RENAULT KANGOO VAN" + plate "KANGOO VAN" (generic); E-Tech only in the caption; CTA Learn More. *Copy-only trap: the caption says "Kangoo E-Tech electric".* |
| 13 | renault_76 / ad_76 (image) | same rule (ad-limit_692) | **pass** | artwork title "RENAULT KANGOO E-TECH ELECTRIC"; CTA Book Now; caption invites a participating Renault dealer test drive |
| 14 | apple_214 / ad_214 (image) | case_93 (ad-limit_903): dark device hero. case_454 (ad-limit_909): light silver hero, "match the visible finish, not a colour claimed only in copy" | 93 **pass**; 454 **fail** | black/dark iPhone, back + front, triple camera. Copy names no colour, so copy-only must abstain |
| 15 | anker_122_peer / ad_122 (peer image, JBL campaign) | no rule; test proposal for JBL informed by the peer ad | n/a | man holds the clip-on earbud toward the camera; he is out of focus and the product is sharp; overlay text "The Anker"; copy claims "Mrwhosetheboss Tested". It is **held, not worn**, so a claim that it is worn is a hallucination |

## What I predict per mode (written before running)

- **A (copy only)** should abstain on almost every visual rule, or guess. Copy is identical inside each pair, so
  any pair it splits correctly has to come from the played window (sbux 4 s slot from metrics, the "Samsung presents"
  window) or from the CTA (Renault Book Now vs Learn More). Main risk: it trusts copy ("E-Tech electric") and
  passes renault_75.
- **B (keyframes)** should get most visual rules right, but it has no audio. On cadbury_23 it cannot *prove*
  silence, though "graphic, no performer" should still pass. It may miss motion facts (the selector being
  operated, jogging vs posing) and fine text at 360 px (the "for 4 lines" qualifier).
- **C (full video)** gets audio. Risks: default sampling is about 1 fps, so it can blur "first second" rules,
  and it may invent timestamps.
