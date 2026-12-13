# Campaign budget agent — HackerRank Orchestrate, December 2026

Recommends which ad variants to fund, in which placements, with how many dollars, for each request in
`dataset/marketing_requests.csv`, and writes `output.csv` in the contract format. A separate evaluator
re-derives every check from the raw records and writes one verdict per case.

## Setup

```bash
cd code
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
```

Python 3.12. `imageio-ffmpeg` ships an ffmpeg binary; no system packages are needed.
`faster-whisper` downloads its `base` model (about 150 MB) on first use for speech evidence.

### Model access (creative checks only)

Allocation, metrics, limits and the evaluator are deterministic Python. A vision model is used only to
read placement rules and to look at creatives. Default backend: a **Modal shared endpoint** (OpenAI-compatible,
per-token billing) serving `Qwen/Qwen4-35B-A3B`.

```bash
# create an endpoint and a proxy token once (Modal CLI, your own workspace)
modal endpoint create --shared --name creative-obs --model Qwen/Qwen4-35B-A3B
modal workspace proxy-tokens create --json        # keep the output OUT of this folder
export MODAL_ENDPOINT_URL=https://<workspace>--ep-creative-obs-server.<region>.modal.direct
export MODAL_PROXY_TOKEN_ID=wk-...   MODAL_PROXY_TOKEN_SECRET=ws-...
```

Model IDs are configurable: `MODAL_ENDPOINT_MODEL` (Modal), `--backend gemini` with `GEMINI_API_KEY` and
`GEMINI_MODEL` (Gemini API), or `--backend modal` for a self-hosted Qwen3-Omni (`serving/modal_omni.py`).
No credential is stored in this folder; see `.env.example`.

**Without any key** the run still reproduces the submitted output: every model response used for the
submission is cached in `cache/gemini/*.json` (keyed by model, prompt and input bytes), and
`--creative cache-only` answers only from that cache.

## Reproduce

```bash
# 1. the submitted output.csv (cache-only = no model calls, identical result)
python main.py --creative cache-only --out ../output.csv --run-id reproduce
# or with live model calls (only cache misses are sent)
python main.py --backend modal-api --out ../output.csv --run-id <run_id>

# 2. evaluator -> evaluation/evaluation.md (one verdict per case)
python evaluation/main.py --output ../output.csv --requests ../dataset/marketing_requests.csv

# 3. token and cost report for the run -> evaluation/usage_report.md
python evaluation/usage_report.py --run traces/<run_id>

# 4. worked samples: agreement with dataset/sample_output.csv
python main.py --creative cache-only --requests ../dataset/sample_marketing_requests.csv --out /tmp/samples.csv --run-id samples
python evaluation/main.py --output /tmp/samples.csv --requests ../dataset/sample_marketing_requests.csv \
    --reference ../dataset/sample_output.csv --report /tmp/eval_samples.md
```

Each run writes `traces/<run_id>/<case_id>.json`: the request, every candidate (ad, placement) with the
reports it used, the active limit, metrics, exclusion reasons, creative checks with evidence, the
allocation mode, what stopped the next dollar, and any ambiguity. `traces/<run_id>/usage.jsonl` logs each
model request (tokens, latency).

## How the agent decides

1. **Evidence at the cutoff** (`agent/data.py`). Only records with `reported_on <= as_of` are used. For each
   delivery the latest report wins, except that dashboard exports and placeholders never replace a signed
   count. A NULL count with a `settles_on` date is *pending*; a missing report or zero denominator is
   *unavailable*. The active ad limit is the one most recently effective on or before the cutoff.
2. **Metrics** (`agent/metrics.py`). Cost per outcome = spend / qualifying outcomes; net value =
   outcomes × (value − incentive) − spend; the secondary rate uses the report's own numerator/denominator.
   Deliveries of the same ad in the same placement are pooled. Historical efficiency is an estimate of
   what the next dollar buys, not a forecast.
3. **Eligibility.** Only eligible scopes of the case with a cap above $0, client (not peer) ads, confirmed
   outcomes, and a *confirmed* secondary metric that meets the limit. Pending or unavailable secondary
   results are not funded. Stated minimum-evidence rules are applied.
4. **Creative eligibility** (`agent/creative_rules.py`), for placements whose signed note or request
   requires something of the creative (about 64 cases):
   - the rule text is parsed into atomic typed checks (model, batched, cached);
   - Python decides CTA, media type, copy language, played-window length (from `video_segment_metrics`),
     silence (ffmpeg peak level over the played window) and speech (ffmpeg + local faster-whisper);
   - the model only *observes* visual and on-screen-text items in timestamped frames taken from the exact
     played window (every 0.25 s for the first 2 s, then every 0.5 s), returning yes/no/unclear, time
     intervals and quoted evidence, plus a shot log (who faces which way); Python applies the rule to the
     window (and the opening seconds where required);
   - "use version X" requirements in the request are judged side by side across the candidate ads;
   - each pair ends **verified_pass**, **verified_fail** or **unknown**. Unknown is never funded (the
     placement cannot be established as eligible); if treating it as a pass would change the plan, the
     alternative is recorded as an ambiguity in the trace and the rationale.
5. **Allocation** (`agent/allocate.py`, `agent/planner.py`).
   - Divisible spend: greedy by objective per historical dollar, filling each pair up to the smallest of
     budget, placement cap, active ad limit and any shared cap. With these caps the constraint family is
     laminar, so greedy is optimal; an integer program (`scipy.optimize.milp`) re-checks every shared-cap
     case and agreed on all of them.
   - Indivisible signed blocks and full-budget alternatives: exhaustive search on projected whole
     outcomes (`floor(price × outcomes / spend)`) or projected net value. Greedy by per-dollar efficiency
     picks the wrong block in 10 of the 20 block cases (e.g. case_54: $71 block → 7 orders vs the chosen
     $150 block → 11).
   - Fixed booking options with a plan-wide secondary limit (case_293, case_442): every combination is
     evaluated against budget, caps, overlap, per-market and combined limits. A per-option greedy would book
     the bundle (17 orders) where the combined plan books both standalone options (20 orders, 10.0%).
6. **Comparisons.** Completed A/B tests visible at the cutoff are reported with both arms (spend, outcomes,
   cost per outcome, secondary counts and limit check); they inform the plan only through the arms'
   own confirmed results. Requested follow-up tests are designed from templates: one varied element (the
   draft question, the best CTA segment of a video, or a failed creative rule), everything else held fixed,
   and a decision rule on the primary metric with the secondary limit. When a request or signed note prices
   the test, its terms are extracted (model) and Python computes the cost of both arms plus fees, the
   budget left after rollout, sample feasibility, and the result date against any requested date. Proposed
   tests never change today's allocation.
7. **Structured test proposals** (`agent/treatment.py`, default `--tests v2`; `--tests v1` reproduces the template-only
   baseline). Python first checks any completed comparison (clean assignment? isolated change or a full-version comparison
   with a different CTA, played window, edition or destination?). Template proposals are kept only when they name a concrete,
   evidence-derived change (a video segment); placeholders and copied peer lines go to Qwen, which returns control, treatment,
   the one changed element, what stays fixed, success rule, guardrail, today's decision and citations as separate fields.
   Python computes cost, balance, shortfall, earliest start, readout and the slot choice, and validates the answer: the control
   is the ad as it runs, one change only, approved cues/CTA/offer kept unless the request names them as the test variable,
   every promise (returns, discounts, guarantees, availability, numbers) grounded in the client's approved copy, brief or
   signed terms, the named reference extract used for peer ideas, and prose consistent with feasibility. Violations are sent
   back for up to two retries. A design that still breaks a hard rule is not published: the proposal says
   "Treatment: not specified", with `treatment_status: unspecified`, a `limitation` (why no supported treatment could be
   written) and a `next_step`. Recommendations that contradict the proposed test (calling an element "the one to isolate"
   while the test holds it fixed) are dropped.
   **Test cost rule** (`tests_design.slot_cost`, `cost_basis` in the output): a quoted slot total is all-in and no fee is
   added; otherwise cost = 2 x per-arm price (slot quote, else stated, else the minimum) + the one-time fee, counted once.
   The fee comes from the slot terms, else the request or signed note ("no setup charge" means 0). Checked by
   `python tests/test_test_costs.py` (synthetic fees, all-in quotes, thousands separators).
   The experiment that chose this design is in `experiments/test_proposals/` (answer key, development set, locked
   regression set, fresh review, before/after example).
8. **Creative answers** (`agent/creative_answers.py`). When a request genuinely asks about the creative
   (what to keep, an edit to apply, a brief, a cue, a peer idea) or for a test, and the deterministic steps
   produced nothing, Qwen writes recommendations from a case brief that holds only cutoff-visible evidence:
   the fixed plan and metrics, ad copy/CTA, peer ads of the campaign, saved creative observations with
   timestamps, video segment engagement, and completed comparisons with both arms and their assignment
   method. Python validates every answer: ad ids belong to the case, source ids exist, quoted text and
   timestamps match the evidence, and a recommendation may be labelled **established** only when a clean
   (randomized, uncontaminated) completed comparison changed that element and met the secondary limit;
   otherwise it is a **hypothesis**. Completed comparisons with contaminated assignment are reported as
   not creditable. Which requests need these fields is decided by `evaluation/requirements_audit.py`
   (audit in `evaluation/omissions_audit.md`; examples in `evaluation/creative_answers_review.md`).
9. **Output** (`agent/compose.py`): allocations, unallocated budget, decision metrics for every eligible pair
   (with creative check evidence), creative keep/avoid notes from verified checks, comparisons, evidence
   references and a templated rationale.

## How the evaluator reviews decisions

`evaluation/main.py` does not import the agent. It re-reads the SQLite files and, per case, checks:
- **Evidence:** cited ids exist and were reported by the cutoff; the request and funded placements are cited.
- **Reasoning:** decision-metric values and limit flags recompute from the records; analyzed comparisons
  match recorded arms; proposed tests have arms/varied/held_fixed/decision_rule and cost fields when priced.
- **Decision:** eligible scopes and client ads only, budget reconciles, placement caps, active ad limits and
  shared caps hold, funded pairs have confirmed outcomes and a passing confirmed secondary metric, at most
  one block, and **every funded pair under a creative rule has a verified pass** (unverified or failed →
  FAIL). It independently re-checks slot length, caption-only placements, CTA and silent cuts without a
  model. It also warns when money is left while a passing pair still has room.
It warns when a request that genuinely needs creative recommendations or a test (same audit rules) has
none, and fails any recommendation labelled established without a clean completed comparison.
Verdict per case: PASS, WARN (soft issues) or FAIL. `evaluation/compare_runs.py` lists allocation and
eligibility changes between two runs.

## Creative-input experiment

`experiments/creative/` holds the labelled set (15 creatives, ground truth written before any model call),
the Gemini mode comparison (copy only / keyframes / full video) and `pilot_modal.py`, which runs the
production check path on the labelled pilot (6 creatives, 11 rules) and a held-out set (9 creatives, 15 rules).
See `experiments/creative/report.md` and `results/*/summary.md`.

## Nondeterminism and reproducibility

- Deterministic: everything except the model observations. Model calls use temperature 0 and a fixed seed,
  but hosted inference can still vary slightly between calls.
- The submitted output is reproducible bit-for-bit from the response cache (`--creative cache-only`).
- A fresh live run can change a creative verdict where the model's reading is borderline; the evaluator
  will flag any funded pair whose creative check is not a verified pass.

## Layout

```
main.py                    entry point (writes output.csv and traces)
agent/                     data, metrics, terms, allocate, planner, creative_rules, tests_design, compose,
                           backends: modal_api.py (default), gemini.py, omni_client.py
serving/modal_omni.py      optional self-hosted Qwen3-Omni deployment (not used for the submission)
evaluation/                evaluator, usage report, run comparison, evaluation.md, usage_report.md
experiments/creative/      creative-input experiment and pilots
cache/                     cached model responses and speech transcripts used by the submitted run
traces/<run_id>/           per-case traces and the usage log of the submitted run
```
