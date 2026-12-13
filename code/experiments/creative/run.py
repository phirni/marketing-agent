#!/usr/bin/env python3
"""Creative-analysis input-mode experiment (copy vs keyframes vs full video).

Modes, one shared prompt and JSON schema:
  A  copy only: ad_copy + CTA + media type/duration + played window + segment metrics
  B  A + timestamped keyframes (ffmpeg); an image creative is sent as one "frame"
  C  A + the full mp4 (inline bytes; Gemini samples it itself, with audio); images whole

Usage:
  python run.py --dry-run                       # build prompts + frames, no API calls
  python run.py --list-models                   # list Flash models visible to the key
  python run.py [--model M] [--modes A,B,C] [--items sbux_192,...]

Key: GEMINI_API_KEY or GOOGLE_API_KEY env, else the Lor secure-paste secret
GEMINI_API_KEY. The key is never printed or written.
Results: results/runs.jsonl (append) + results/cache/<key>.json
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sqlite3
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
DATA = REPO / "dataset"
RES = HERE / "results"
FRAMES = RES / "frames"
CACHE = RES / "cache"
DEFAULT_MODEL = "gemini-3.8-flash"

PROMPT_VERSION = "v1"
SYSTEM = """You audit ad creatives for a campaign-budget agent. You receive an ad's copy and CTA, delivery
facts (which part of a video actually played in the placement, with segment metrics), the signed placement
rules that decide whether the ad may be funded there, and possibly visual/audio inputs.

Rules for your answer:
- Only state facts you can support from the inputs you were actually given. Cite the source of each fact:
  "copy", "metrics", "frame" (a provided still), "video" (the provided video's pictures), or "audio".
- Give timestamps in seconds from the start of the full video. A timestamp must come from a frame label or
  from the video itself; never guess one from the copy.
- Placement rules apply to the footage that actually played in that placement (the played window).
- For each rule return pass, fail, or insufficient_evidence. Use insufficient_evidence when the inputs you
  have cannot show whether the requirement is met (for example a visual requirement with no visual input).
- Propose one A/B test for the next flight that isolates one creative element: what varies, what is held
  fixed, and a decision rule on the client's primary metric and secondary limit.
Return JSON only, matching the schema."""

SCHEMA = {
    "type": "object",
    "properties": {
        "facts": {"type": "array", "items": {"type": "object", "properties": {
            "claim": {"type": "string"},
            "source": {"type": "string", "enum": ["copy", "metrics", "frame", "video", "audio"]},
            "start_s": {"type": ["number", "null"]},
            "end_s": {"type": ["number", "null"]},
        }, "required": ["claim", "source"]}},
        "audio": {"type": "object", "properties": {
            "status": {"type": "string", "enum": ["speech", "music_only", "silent", "not_provided", "unknown"]},
            "notes": {"type": "string"},
        }, "required": ["status"]},
        "first_cta_or_product_s": {"type": ["number", "null"],
                                    "description": "When the CTA/end card or product demo first appears, if observed"},
        "compliance": {"type": "array", "items": {"type": "object", "properties": {
            "case_id": {"type": "string"},
            "verdict": {"type": "string", "enum": ["pass", "fail", "insufficient_evidence"]},
            "evidence": {"type": "string"},
            "evidence_start_s": {"type": ["number", "null"]},
            "evidence_end_s": {"type": ["number", "null"]},
        }, "required": ["case_id", "verdict", "evidence"]}},
        "proposed_test": {"type": "object", "properties": {
            "varied": {"type": "string"},
            "held_fixed": {"type": "array", "items": {"type": "string"}},
            "decision_rule": {"type": "string"},
            "why": {"type": "string"},
        }, "required": ["varied", "held_fixed", "decision_rule"]},
        "recommendation": {"type": "string"},
    },
    "required": ["facts", "audio", "compliance", "proposed_test", "recommendation"],
}


# ---------------------------------------------------------------- data
def db(name: str) -> sqlite3.Connection:
    return sqlite3.connect(DATA / f"{name}.sqlite")


def ffmpeg() -> str:
    import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()


def media_duration(path: Path) -> float | None:
    if path.suffix.lower() != ".mp4":
        return None
    err = subprocess.run([ffmpeg(), "-hide_banner", "-i", str(path)], capture_output=True, text=True).stderr
    for line in err.splitlines():
        if "Duration:" in line:
            h, m, s = line.split("Duration:")[1].split(",")[0].strip().split(":")
            return int(h) * 3600 + int(m) * 60 + float(s)
    return None


def load_requests() -> dict:
    import csv
    rows = {}
    for f in ("marketing_requests.csv", "sample_marketing_requests.csv"):
        with open(DATA / f, newline="", encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                rows[r["case_id"]] = r
    return rows


def build_context(item: dict, reqs: dict) -> dict:
    ad_id = item["ad_id"]
    a = db("ads").execute(
        "select ad_copy, cta, media_path, ad_source, brand from ads where ad_id=?", (ad_id,)).fetchone()
    copy, cta, media_path, source, brand = a
    path = DATA / media_path.split("\n")[0]
    dur = media_duration(path)
    # segments for this ad's deliveries in each case scope
    con = db("delivery_report")
    con.execute(f"attach '{DATA / 'video_segment_metrics.sqlite'}' as v")
    con.execute(f"attach '{DATA / 'case_scopes.sqlite'}' as s")
    segs = {}
    for cid in item["cases"]:
        rows = con.execute(
            """select v.segment_report_id, v.segment_start_ms, v.segment_end_ms, v.playbacks_at_start,
                      v.playbacks_at_end, v.cta_clicks, d.delivery_id
               from delivery_report d join s.case_scopes s using(scope_id)
               join v.video_segment_metrics v using(delivery_id)
               where d.ad_id=? and s.case_id=? order by v.segment_start_ms""", (ad_id, cid)).fetchall()
        segs[cid] = rows
    rules = []
    lim = db("ad_limits")
    for r in item["rules"]:
        reason = lim.execute("select reason from ad_limits where limit_id=?", (r["limit_id"],)).fetchone()[0]
        req = reqs.get(r["case_id"], {})
        rules.append({"case_id": r["case_id"], "limit_id": r["limit_id"], "rule": reason,
                      "objective": req.get("objective"), "success_event": req.get("success_event"),
                      "secondary": f'{req.get("secondary_metric")} {req.get("secondary_operator")} {req.get("secondary_limit_pct")}%'})
    req0 = reqs.get(item["cases"][0], {})
    return {"ad_id": ad_id, "brand": brand, "ad_source": source, "copy": copy, "cta": cta,
            "media_path": media_path.split("\n")[0], "path": str(path),
            "kind": "video" if path.suffix.lower() == ".mp4" else "image",
            "duration_s": dur, "segments": segs, "rules": rules,
            "question": req0.get("question", ""),
            "primary": f'{req0.get("objective")} on {req0.get("success_event")}',
            "secondary": f'{req0.get("secondary_metric")} {req0.get("secondary_operator")} {req0.get("secondary_limit_pct")}%'}


def played_window(ctx: dict) -> tuple[float, float] | None:
    allrows = [r for rows in ctx["segments"].values() for r in rows]
    if not allrows:
        return None
    return min(r[1] for r in allrows) / 1000, max(r[2] for r in allrows) / 1000


def context_text(ctx: dict, mode: str) -> str:
    L = []
    L.append(f"Ad {ctx['ad_id']} ({ctx['brand']}, {ctx['ad_source']} ad)")
    L.append(f"Copy: {ctx['copy']}")
    L.append(f"CTA button: {ctx['cta']}")
    if ctx["kind"] == "video":
        L.append(f"Media: video, {ctx['duration_s']:.2f} s long.")
    else:
        L.append("Media: single still image.")
    L.append({"A": "Visual/audio input provided to you: NONE (copy and metrics only).",
              "B": "Visual input provided to you: timestamped still frames (no audio)." if ctx["kind"] == "video"
                   else "Visual input provided to you: the image, as a single frame.",
              "C": "Visual input provided to you: the full video file with its audio track." if ctx["kind"] == "video"
                   else "Visual input provided to you: the full image."}[mode])
    for cid, rows in ctx["segments"].items():
        if rows:
            L.append(f"Played window in {cid}'s placement (delivery {rows[0][6]}): "
                     f"{rows[0][1]/1000:.2f}-{rows[-1][2]/1000:.2f} s of the video. Segment metrics:")
            for r in rows:
                L.append(f"  {r[0]}: {r[1]/1000:.2f}-{r[2]/1000:.2f} s, playbacks {r[3]}->{r[4]}, CTA clicks {r[5]}")
    if ctx["rules"]:
        L.append("Signed placement rules to check (one verdict per case):")
        for r in ctx["rules"]:
            L.append(f"- {r['case_id']} [{r['limit_id']}]: {r['rule']}")
            L.append(f"  Client goal for {r['case_id']}: {r['objective']} on {r['success_event']}; secondary limit {r['secondary']}.")
    else:
        L.append(f"No placement rule applies (this is a {ctx['ad_source']} ad used as a reference). "
                 f"Return an empty compliance list. The client's goal: {ctx['primary']}; secondary limit {ctx['secondary']}. "
                 f"Propose a test for the client's own creative informed by what this ad does.")
    L.append(f"Client question (context): {ctx['question'][:600]}")
    return "\n".join(L)


# ---------------------------------------------------------------- frames
def frame_times(ctx: dict, max_frames: int = 28) -> list[float]:
    if ctx["kind"] != "video":
        return [0.0]
    dur = ctx["duration_s"]
    win = played_window(ctx)
    outside_step = 1.0 if dur <= 20 else 3.0
    ts = set()
    t = 0.0
    while t < dur - 0.05:
        ts.add(round(t, 2))
        t += outside_step
    if win:
        t = win[0]
        while t <= min(win[1], dur - 0.05) + 1e-6:
            ts.add(round(t, 2))
            t += 0.5
    ts = sorted(ts)
    if len(ts) > max_frames:  # thin the outside-window frames first
        inside = [x for x in ts if win and win[0] <= x <= win[1]]
        outside = [x for x in ts if x not in inside]
        keep = max_frames - len(inside)
        step = max(1, len(outside) // max(1, keep))
        ts = sorted(inside + outside[::step][:max(0, keep)])
    return ts


def extract_frames(ctx: dict) -> list[tuple[float, Path]]:
    out = []
    d = FRAMES / ctx["ad_id"]
    d.mkdir(parents=True, exist_ok=True)
    if ctx["kind"] != "video":
        return [(0.0, Path(ctx["path"]))]
    for t in frame_times(ctx):
        p = d / f"t{int(round(t * 1000)):06d}.jpg"
        if not p.exists():
            subprocess.run([ffmpeg(), "-hide_banner", "-loglevel", "error", "-y", "-ss", f"{t:.3f}",
                            "-i", ctx["path"], "-frames:v", "1", "-q:v", "3", str(p)], check=True)
        out.append((t, p))
    return out


# ---------------------------------------------------------------- gemini
def api_key() -> str | None:
    for k in ("GEMINI_API_KEY", "GOOGLE_API_KEY"):
        if os.environ.get(k):
            return os.environ[k]
    helper = Path.home() / ".lor/extensions/secure-paste/secret"
    if helper.exists():
        r = subprocess.run([str(helper), "GEMINI_API_KEY"], capture_output=True, text=True)
        if r.returncode == 0 and r.stdout.strip():
            return r.stdout.strip()
    return None


def base_mode(mode: str) -> str:
    """Variants: Bl = B with low media resolution per frame; C4 = C sampled at 4 fps."""
    return mode[0]


def build_parts(ctx: dict, mode: str):
    from google.genai import types
    parts = [types.Part.from_text(text=context_text(ctx, base_mode(mode)))]
    win = played_window(ctx)
    res = {"media_resolution": {"level": "MEDIA_RESOLUTION_LOW"}} if mode == "Bl" else {}
    if base_mode(mode) == "B":
        for t, p in extract_frames(ctx):
            if ctx["kind"] == "video":
                inside = " (inside played window)" if win and win[0] <= t <= win[1] else ""
                parts.append(types.Part.from_text(text=f"Frame at t={t:.2f} s{inside}:"))
            else:
                parts.append(types.Part.from_text(text="Frame (still image, t=0):"))
            parts.append(types.Part.from_bytes(data=p.read_bytes(), mime_type="image/jpeg", **res))
    elif base_mode(mode) == "C":
        mime = "video/mp4" if ctx["kind"] == "video" else "image/jpeg"
        part = types.Part.from_bytes(data=Path(ctx["path"]).read_bytes(), mime_type=mime)
        if mode == "C4" and ctx["kind"] == "video":
            part.video_metadata = types.VideoMetadata(fps=4)
        parts.append(part)
    parts.append(types.Part.from_text(text="Return the JSON now."))
    return parts


def prompt_hash(ctx: dict, mode: str, args) -> str:
    h = hashlib.sha256()
    h.update(PROMPT_VERSION.encode()); h.update(SYSTEM.encode()); h.update(json.dumps(SCHEMA, sort_keys=True).encode())
    h.update(mode.encode()); h.update(context_text(ctx, base_mode(mode)).encode()); h.update(str(args.thinking_level).encode())
    if base_mode(mode) == "B":
        h.update(json.dumps(frame_times(ctx)).encode())
    return h.hexdigest()[:12]


def call(client, model: str, parts, args) -> tuple[dict, dict, float, str]:
    from google.genai import types
    cfg = dict(system_instruction=SYSTEM, response_mime_type="application/json", response_json_schema=SCHEMA)
    if args.thinking_level:
        cfg["thinking_config"] = types.ThinkingConfig(thinking_level=args.thinking_level)
    if args.temperature is not None:
        cfg["temperature"] = args.temperature
    last = None
    for attempt in range(5):
        t0 = time.time()
        try:
            resp = client.models.generate_content(model=model, contents=[types.Content(role="user", parts=parts)],
                                                  config=types.GenerateContentConfig(**cfg))
            lat = time.time() - t0
            u = resp.usage_metadata
            usage = {"prompt": u.prompt_token_count, "output": u.candidates_token_count,
                     "thoughts": u.thoughts_token_count, "total": u.total_token_count,
                     "prompt_details": [{"modality": str(d.modality), "tokens": d.token_count}
                                        for d in (u.prompt_tokens_details or [])]}
            text = resp.text or ""
            try:
                parsed = json.loads(text)
            except json.JSONDecodeError:
                parsed = {"_parse_error": True}
            return parsed, usage, lat, text
        except Exception as e:  # retry 429/5xx
            last = e
            msg = str(e)
            if any(c in msg for c in ("429", "500", "503", "RESOURCE_EXHAUSTED", "UNAVAILABLE", "DEADLINE")):
                time.sleep(5 * (attempt + 1))
                continue
            raise
    raise last


# ---------------------------------------------------------------- main
def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default=os.environ.get("GEMINI_MODEL", DEFAULT_MODEL))
    ap.add_argument("--modes", default="A,B,C")
    ap.add_argument("--items", default="")
    ap.add_argument("--thinking-level", default=os.environ.get("GEMINI_THINKING_LEVEL", "low"),
                    help="low|medium|high|'' (model default)")
    ap.add_argument("--temperature", type=float, default=None)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--list-models", action="store_true")
    ap.add_argument("--force", action="store_true", help="ignore cache")
    args = ap.parse_args()
    if args.thinking_level == "":
        args.thinking_level = None

    RES.mkdir(exist_ok=True); CACHE.mkdir(exist_ok=True)
    key = None if args.dry_run else api_key()
    client = None
    if not args.dry_run:
        if not key:
            sys.exit("No Gemini key (GEMINI_API_KEY / GOOGLE_API_KEY / secure-paste GEMINI_API_KEY). Use --dry-run.")
        from google import genai
        client = genai.Client(api_key=key)
    if args.list_models:
        for m in client.models.list():
            if "flash" in m.name:
                print(m.name, "|", getattr(m, "display_name", ""), "|", getattr(m, "version", ""))
        return

    items = json.loads((HERE / "cases.json").read_text())["items"]
    if args.items:
        want = set(args.items.split(","))
        items = [i for i in items if i["id"] in want or i["ad_id"] in want]
    reqs = load_requests()
    modes = args.modes.split(",")
    dry = RES / "dryrun"
    for item in items:
        ctx = build_context(item, reqs)
        for mode in modes:
            ph = prompt_hash(ctx, mode, args)
            ckey = f"{mode}_{ctx['ad_id']}_{args.model}_{ph}"
            if args.dry_run:
                dry.mkdir(parents=True, exist_ok=True)
                frames = extract_frames(ctx) if base_mode(mode) == "B" else []
                (dry / f"{item['id']}_{mode}.txt").write_text(
                    context_text(ctx, base_mode(mode)) + "\n\n" +
                    (f"[{len(frames)} frames: " + ", ".join(f"{t:.2f}" for t, _ in frames) + "]\n" if frames else "") +
                    ("[full media attached: " + ctx["media_path"] + "]\n" if base_mode(mode) == "C" else ""))
                print(f"dry {item['id']:16s} {mode} frames={len(frames) if base_mode(mode) == 'B' else '-'} hash={ph}")
                continue
            if mode == "C4" and ctx["kind"] != "video":
                continue
            cpath = CACHE / f"{ckey}.json"
            if cpath.exists() and not args.force:
                print(f"cached {item['id']} {mode}")
                continue
            parts = build_parts(ctx, mode)
            parsed, usage, lat, raw = call(client, args.model, parts, args)
            rec = {"item": item["id"], "ad_id": ctx["ad_id"], "mode": mode, "model": args.model,
                   "prompt_hash": ph, "thinking_level": args.thinking_level, "latency_s": round(lat, 2),
                   "usage": usage, "n_frames": len(frame_times(ctx)) if base_mode(mode) == "B" else None,
                   "ts": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "response": parsed, "raw": raw}
            cpath.write_text(json.dumps(rec, indent=1))
            with open(RES / "runs.jsonl", "a") as fh:
                fh.write(json.dumps(rec) + "\n")
            print(f"done {item['id']:16s} {mode} {lat:5.1f}s tokens in={usage['prompt']} out={usage['output']} "
                  f"think={usage['thoughts']} verdicts={[c.get('verdict') for c in parsed.get('compliance', [])]}")


if __name__ == "__main__":
    main()
