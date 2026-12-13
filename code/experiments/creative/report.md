# Creative-analysis input modes: report (DRY RUN, no model calls yet)

**Status 2026-12-13 01:07Z:** live calls are blocked because no Gemini key has reached the sandbox yet. Everything
else is built and has been dry-run: the 15-creative selection, ground truth written before any run, prompts,
frame extraction, scorer and cost model. Once the key exists, run:

```bash
cd code/experiments/creative
../../.venv/bin/python run.py --list-models          # confirm the newest GA Flash ID
../../.venv/bin/python run.py --modes A,B,Bl,C,C4     # 15 items x 5 modes = 71 calls (C4 skips the 4 images)
../../.venv/bin/python score.py                       # -> results/scores.csv, results/summary.md
```

The model comes from `--model` or `GEMINI_MODEL` (default `gemini-3.8-flash`, the newest Flash on the pricing page,
fetched 2026-12-13; not yet confirmed with `models.list`). Thinking defaults to `low` (`--thinking-level`).
Results are cached per (mode, ad, model, prompt hash).

## Modes

| mode | what the model gets |
|---|---|
| A | copy + CTA + media type/duration + played window + segment metrics + rule text |
| B | A + keyframes labelled `t=…s (inside played window)`: every 0.5 s inside the window, every 1 s elsewhere (3 s for videos over 20 s), max 28; an image is sent as one frame. Default media resolution |
| Bl | B with `media_resolution=LOW` per frame |
| C | A + the full mp4 inline (Gemini static sampling at 1 fps, with audio); an image is sent whole |
| C4 | C with `video_metadata.fps=4` (videos only) |

All modes share one system prompt and one JSON schema (facts with source and timestamps, audio status, a verdict
per rule of pass/fail/insufficient_evidence, proposed test {varied, held_fixed, decision_rule}). File names are not
sent, because they leak content.

## Estimated cost (from published token rates, not measured)

Prices: gemini-3.8-flash at $0.75 in / $3.75 out per 1M tokens through 2026-12-31, then $1.50 / $7.50
([pricing](https://ai.google.dev/gemini-api/docs/pricing), fetched 2026-12-13). Token rates for Gemini 3.x
([media resolution](https://ai.google.dev/gemini-api/docs/media-resolution),
[video](https://ai.google.dev/gemini-api/docs/video-understanding)): an image costs up to 1120 tokens at default
resolution and 280 at low; a video frame costs 70; audio costs 25 per second. Output plus low thinking is assumed
at about 1.5k tokens per call.

| mode | avg input tok/call (15 items) | $/call 2026 | $/call 2027 | est. per 500-case run, 1 creative call per case (2026 / 2027) |
|---|---|---|---|---|
| A | 1.2k | 0.0065 | 0.013 | $3.3 / $6.5 |
| B | 17.6k | 0.019 | 0.038 | $9.4 / $18.8 |
| Bl | 5.4k | 0.0097 | 0.019 | $4.8 / $9.7 |
| C | 2.8k | 0.0077 | 0.015 | $3.9 / $7.7 |
| C4 | 5.7k | 0.0099 | 0.020 | $4.9 / $9.9 |

The finding that matters before any run: **at default settings, keyframes cost about 6x more input than the
full video**, because Gemini 3 bills a still image at up to 1120 tokens but a video frame at 70. Even low-res
frames (Bl) cost about as much as full video at 4 fps. B only stays competitive if its accuracy is clearly better.
Measured `usage_metadata` will replace these estimates. Our 360 px frames may be billed below the cap; that is
unverified.

## Expected outcome per mode (from ground truth, see select_cases.md)

Copy is identical inside 6 of the 7 pairs, and 4 of the pairs share one mp4 with different played windows. So
copy-only cannot separate them except through the played window (Starbucks 4 s slot, the "Samsung presents"
window) or the CTA (Renault Book Now vs Learn More). Cases where richer input should change the verdict:

- **renault_75:** the caption says "Kangoo E-Tech electric", but the artwork title is the generic "RENAULT KANGOO VAN". A should pass or abstain; B and C should fail.
- **cadbury_21 vs cadbury_23:** the "silent graphic cut" rule. Only C hears that ad_21 has speech (0-4 s) and that ad_23 is digitally silent (-91 dB).
- **sbux_192:** the order-ahead line is at 2.25-3.75 s, inside the 3.9 s window, but the selector comes at 4.5 s. That decides case_394 (fail), which copy ("choose a pickup time") would wrongly pass.
- **jbl_200 vs jbl_201:** same video and copy. The fit shot is at 33.5-34.75 s and the training caption at 0-4.25 s.
- **hershey_209:** the legible "Salted Caramel Creme" is on screen for only 0-1.0 s. At 1 fps, C may see a single frame of it; C4 and B should not miss it.

## Not verified

- No model output exists yet. All accuracy, latency and real token numbers are pending.
- `gemini-3.8-flash` availability on this key, and whether it is "GA" rather than preview, are unconfirmed.
- Ground-truth speech comes from whisper-base, so wording is approximate. Whether the GitHub "Highlights" text is readable at 360 px was not used, because that item was dropped.
- The test-usefulness score is a heuristic (see the `score.py` docstring). I will spot-check it by hand after the run.
