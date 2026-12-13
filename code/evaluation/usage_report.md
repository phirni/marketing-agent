# Token usage and cost report

Run: `run-final-v4` (the run that wrote the submitted `output.csv`). Requests in the run: **500**.

Allocation, metrics, limits, budgets and the evaluator are deterministic Python and use no model.
The model is used only for (1) parsing placement-rule text into typed checks, (2) observing creatives
(timestamped frames from the played window, or the image), (3) extracting test-slot terms, and (4) writing creative
recommendations / missing test designs for requests that ask for them (validated in Python).

## Per model

| provider | model | purpose | requests (live / from cache) | input tokens | output tokens | est. cost USD |
|---|---|---|---|---|---|---|
| Modal (shared endpoint) | `Qwen/Qwen4-35B-A3B` | creative_answer | 109 (0 / 109) | 153,175 | 121,061 | 0.0528 |
| Modal (shared endpoint) | `Qwen/Qwen4-35B-A3B` | observe_image_frames | 32 (0 / 32) | 41,426 | 8,937 | 0.0057 |
| Modal (shared endpoint) | `Qwen/Qwen4-35B-A3B` | observe_text_frames | 3 (0 / 3) | 2,830 | 636 | 0.0004 |
| Modal (shared endpoint) | `Qwen/Qwen4-35B-A3B` | observe_video_frames | 28 (0 / 28) | 311,151 | 13,981 | 0.0237 |
| Modal (shared endpoint) | `Qwen/Qwen4-35B-A3B` | rule_parse_batch | 7 (0 / 7) | 8,585 | 4,050 | 0.0020 |
| Modal (shared endpoint) | `Qwen/Qwen4-35B-A3B` | test_terms | 33 (0 / 33) | 18,488 | 4,818 | 0.0028 |
| Modal (shared endpoint) | `Qwen/Qwen4-35B-A3B` | theme_compare | 20 (0 / 20) | 25,777 | 2,197 | 0.0023 |
| Modal (shared endpoint) | `Qwen/Qwen4-35B-A3B` | treatment_design | 198 (0 / 198) | 327,141 | 126,449 | 0.0652 |
| **Modal (shared endpoint)** | **`Qwen/Qwen4-35B-A3B` total** | | **430** | **888,573** | **282,129** | **0.1549** |

## Overall

- Model requests: **430**
- Input tokens: **888,573** · Output tokens: **282,129** · Total tokens: **1,170,702**
- Average tokens per request in the run (500 requests): **2,341.4**
- Estimated total cost: **$0.1549** · per request: **$0.000310**

Most of the 500 requests need no model call: only cases whose placement carries a creative rule, or that
price a test, trigger one. Calls are batched (all rule texts in a few requests; one observation per creative
and played window), and every response is cached, so a rerun of the same inputs makes no new requests.

## Latency (live requests)


## Prices used

- `Qwen/Qwen4-35B-A3B`: $0.06/1M input, $0.36/1M output — Modal Model Library page for Qwen4 35B A3B (shared endpoint), checked 2026-12-13
- `gemini-3.8-flash`: $0.5/1M input, $3.0/1M output — Google AI pricing page, paid tier, checked 2026-12-13 (not used in the final run)

Local tools with no API cost: ffmpeg (frames, audio level), faster-whisper `base` on CPU (speech evidence).
