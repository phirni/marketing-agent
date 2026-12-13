# Creative-analysis input modes: pilot report (PARTIAL: 2 of 6 creatives)

**Status 2026-12-13 01:35Z.** The free-tier quota is 20 requests/day per model
(`GenerateRequestsPerDayPerProjectPerModel-FreeTier`). It ran out after 10 pilot calls plus 2 smoke calls on
`gemini-3.8-flash`. Results below cover **Cadbury ad_21 and ad_23 across all five modes (10 calls)**. Hershey
ad_209, Starbucks ad_192, Renault ad_75 and JBL ad_200 (19 calls) are still to run. Per instruction, I did not switch models.

**Resume** after the daily quota resets: the remaining 19 calls fit in one day's 20. Cached calls are skipped,
and on a daily-quota 429 the script exits with code 3 and prints this same command:

```bash
cd code/experiments/creative
../../.venv/bin/python run.py --modes A,B,Bl,C,C4      # model: gemini-3.8-flash (GEMINI_MODEL / --model), paced at 5 RPM (--rpm)
../../.venv/bin/python score.py                         # -> results/summary.md, rule_scores.csv, obs_scores.csv, calls.csv
```

## Design (v2-observe)

- The model returns **observations only**: audio status, `speech_present`, speech intervals with text, and for
  each named cue a status (seen / not_seen / cannot_tell) with `first_visible_s` / `last_visible_s` and evidence,
  plus on-screen text with times. It never returns a pass/fail verdict.
- `score.py` applies each placement rule in Python, using the played window from `video_segment_metrics` and
  the rule logic in `pilot_cases.json`. It reports outcomes as wrong / abstain / correct by **rule type** and by
  **observation type**. Timing tolerances are ±0.75 s for cues and ±1.0 s for speech onset.
- Modes:
  - A: copy only.
  - B: timestamped keyframes at default resolution.
  - Bl: the same keyframes at `media_resolution=LOW`.
  - C: the full mp4 inline (1 fps default sampling, with audio).
  - C4: the full mp4 at `fps=4`.
- Ground truth was written before any call (`select_cases.md`, `pilot_cases.json`). One correction was made
  afterwards: the Cadbury "Postal Service" sign is visible from 0.0 s (a full-res frame at 0.24 s), not 0.75 s.
  It changes no score.

## Results (measured, gemini-3.8-flash, thinking_level=low)

### Rule verdicts by rule type × mode (wrong / abstain / n)

| rule type | A | B | Bl | C | C4 |
|---|---|---|---|---|---|
| silent_cut (case_237 ×2) | 0 / 2 / 2 | 0 / 1 / 2 | 0 / 1 / 2 | **0 / 0 / 2** | **0 / 0 / 2** |
| visual_cue_in_window (case_614 ×2) | 0 / 2 / 2 | **0 / 0 / 2** | **0 / 0 / 2** | **0 / 0 / 2** | **0 / 0 / 2** |
| brief_visual_cue_in_window, artwork_text | not run yet | | | | |

### Observations by type × mode (wrong / abstain / n)

| observation type | A | B | Bl | C | C4 |
|---|---|---|---|---|---|
| on_screen_text (presence) | 0 / 5 / 5 | 0 / 0 / 5 | 0 / 0 / 5 | 0 / 0 / 5 | 0 / 0 / 5 |
| on_screen_text timing ±0.75 s | - | 0 / 0 / 4 | 0 / 0 / 4 | 0 / 0 / 4 | 0 / 0 / 4 |
| scene_detail (live person, booth board) | 0 / 4 / 4 | 0 / 0 / 4 | 0 / 0 / 4 | 0 / 0 / 4 | 0 / 0 / 4 |
| scene_detail timing | - | 0 / 0 / 2 | 0 / 0 / 2 | 0 / 0 / 2 | 0 / 0 / 2 |
| early_voiceover (ad_21) | 0 / 1 / 1 | 0 / 1 / 1 | 0 / 1 / 1 | 0 / 0 / 1 | 0 / 0 / 1 |
| silent_audio (ad_23) | 0 / 1 / 1 | 0 / 1 / 1 | 0 / 1 / 1 | 0 / 0 / 1 | 0 / 0 / 1 |

No wrong observations or verdicts in any mode. Every mode either knew or abstained; copy-only (A) abstained
on everything, as instructed. The difference between modes is coverage, not accuracy.

### Tokens, cost, latency (measured `usage_metadata`, mean per call)

| mode | prompt tok | media tok | out tok | $/call 2026 | $/call 2027 | latency (s) |
|---|---|---|---|---|---|---|
| A | 454 | 0 | 400 | 0.0018 | 0.0037 | 7.6-10.5 |
| B | 18,768 | 18,150 (≈1,100 per frame) | 802 | 0.0171 | 0.0342 | 6.4-11.2 |
| Bl | 4,974 | 4,356 (≈264 per frame) | 830 | 0.0068 | 0.0137 | 8.3-10.5 |
| C | 1,180 | 728 (≈91 per video second, audio included; no separate AUDIO line) | 712 | 0.0036 | 0.0071 | 14.0-14.3 |
| C4 | 2,764 | 2,312 (≈289 per video second) | 798 | 0.0051 | 0.0101 | 5.5-16.5 |

Prices: gemini-3.8-flash at $0.75 in / $3.75 out per 1M tokens through 2026-12-31, then $1.50 / $7.50
([pricing page](https://ai.google.dev/gemini-api/docs/pricing), fetched 2026-12-13). Thinking tokens were
reported as `None` at `thinking_level=low`.

**Measured cost per 500-case run**, assuming one creative call per case with 6-10 s videos like these
(scale by video length and by creatives per case):

| mode | 2026 | 2027 |
|---|---|---|
| A | $0.9 | $1.8 |
| B | $8.5 | $17 |
| Bl | $3.4 | $6.8 |
| C | $1.8 | $3.6 |
| C4 | $2.5 | $5.1 |

Full video is cheaper than keyframes. Gemini bills each 360 px still at about 1,100 tokens (264 at low
resolution), but a video second at about 91 tokens.

## Where richer input changed the verdict (real outputs)

1. **Cadbury ad_23, case_237 "silent graphic cut", A/B/Bl abstain → C/C4 pass (correct).** Every frame mode saw
   the visual conditions: no live person, "Search Cadbury Secret Santa" at 0.0 s, the gift promise at 0.5 s
   (B/Bl) or 0.0 s (C/C4). But frames carry no audio, so the rule cannot be cleared. C and C4 reported
   `audio.status = "silent"` with no speech, which matches volumedetect (-91 dB). Only full video makes this ad
   bookable.
2. **Cadbury ad_21, case_237, A abstain → B/Bl/C/C4 fail (correct), on different evidence.**
   - B/Bl failed it on the picture alone: a live presenter first visible at 0.5 s.
   - C/C4 also caught the audio: speech "Send a free gift secretly to someone special." at 0.8-4.5 s (C) and
     0.85-4.15 s (C4).
   For the silent-cut rule, visual evidence is enough to *reject*, but only audio can *approve*.
3. **Cadbury ad_21, case_614 live-booth cut, A abstain → pass in all visual modes (correct).** The "Postal
   Service" booth sign was seen from 0.0 s, and the presenter's purple board reading "Send a free gift secretly"
   from 1.0 s (B/Bl), 0.5 s (C) or 0.75 s (C4). Truth is ≈0.75 s.
4. **Cadbury ad_23, case_614, A abstain → fail in all visual modes (correct):** no sign, no presenter, no board.

**Where richer input hurt:** no case in the scored pilot. Two caveats:
- C at 1 fps is coarse. It put the live person at 0.0 s (truth 0.5) and the board at 0.5 s (truth 0.75).
- In the v1 smoke call on Starbucks ad_192 (archived in `results/v1_smoke/`), C put "Pick the time that works
  for you" at 3.40 s (truth 4.25) and the selector at 4.20 s (truth 4.5). That is about 0.3-0.85 s early, right
  at the 3.9 s window edge that decides case_394. It still reached the correct verdict, but this is exactly
  where C4 or B should be compared once the Starbucks calls run.
- Whisper put the ad_21 speech onset at 0.0 s and Gemini at 0.8 s. Whisper's segment starts are coarse, so
  the true onset is uncertain (it passes the ±1 s check either way).

## Cheapest reliable mode per rule type (provisional, n=2 per type)

| rule type | cheapest mode with 0 wrong and 0 abstain | note |
|---|---|---|
| silent_cut / anything that needs audio | **C** ($0.0036/call) | frames can only reject, never approve |
| visual_cue_in_window (cue on screen for seconds) | **Bl** for short assets; **C** is cheaper for ≥8 s of video | Bl ≈ 264 tok/frame vs C ≈ 91 tok/s |
| brief_visual_cue_in_window (≤1 s, window edges) | untested: Hershey 0-1 s wrapper, Starbucks 3.9 s window | expect C4 or Bl; C at 1 fps is suspect (see caveat) |
| artwork_text (images) | untested: Renault ad_75 | for images, B = C = one image (≈1,100 tok); Bl at 264 tok may lose small text |

**Provisional recommendation for the production agent:** use C (full video, default 1 fps) for every video
creative, and C4 only when a rule names a sub-second cue or the played window ends within about 1 s of a cue.
Send images whole. Keep copy-only for cases with no creative rule. That costs roughly $2-3 per 500 cases in
2026 and $4-5 in 2027 at one call per case.

## Not verified

- 4 of 6 pilot creatives, including the brief-cue and artwork cases, have no results yet. n=2 per rule type
  is far too small to call any mode "reliable".
- Each call ran once. Run-to-run variance at default temperature was not measured.
- Speech-onset ground truth is approximate (whisper base).
- The Cadbury ad_21 "search line" truth is not settled, so it is not scored. All modes said not_seen.
- The 500-case cost extrapolates from 6-10 s videos; longer creatives (JBL is 54 s) cost proportionally more
  in C and C4.
- The daily reset time of the free-tier quota was not checked.
- The earlier 15-creative design (`select_cases.md`, `cases.json`) is kept. Only the 6-item pilot uses the
  observation schema.
