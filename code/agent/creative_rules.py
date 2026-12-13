"""Creative eligibility: placement rules about what the served creative must show.

Flow per case (only for pairs that already pass the numeric checks, to save quota):
  1. Collect rule texts: the active ad limit's note (when it is a creative rule) and the
     question's "Placement approval requires the shipped creative to use ..." line.
  2. Parse each distinct rule text into typed checks with one text-only Gemini call (cached).
  3. Decide what Python can check alone: CTA, media type, copy language/wording, played-window
     length, and digital silence (ffmpeg volume over the played window).
  4. For visual / speech checks, Gemini returns OBSERVATIONS only (yes/no/unclear, time
     intervals, quoted evidence). Python applies the rule against the played window.
Each pair ends as verified_pass, verified_fail or unknown, with evidence per check.
"""
from __future__ import annotations

import json
import os
import re
import subprocess
from dataclasses import dataclass, field
from pathlib import Path

from .data import Dataset
from .gemini import CACHE_DIR, Gemini

GENERIC = re.compile(
    r"^(Placement approval for this variant and segment\.|Current signed spend clearance|Current approved ceiling|Approved local backup|"
    r"Earlier provisional|Next allocation window|Provisional clearance before|Revised placement clearance|Signed indivisible|"
    r"Signed account finance|Signed placement clearance for the current rollout\.$|Next-cycle finance|The available stock supports|"
    r"Signed Northeast rollout|Provisional allocation before|Updated operations approval|Next release for|Boston operations|"
    r"The dealer|The creative names the other market)")
TEST_SLOT = re.compile(r"per arm|test slot|Both slots attach|readout setup", re.I)
BOILER = re.compile(r"^(Cross-check this unit against the same placement sign-off\. |Signed trafficking handoff for both trial variants in this placement\. |"
                    r"Preliminary slot spec superseded by the signed handoff\. )")

CHECK_KINDS = ["visual_present", "visual_absent", "onscreen_text_present", "onscreen_text_absent", "text_anywhere", "theme_match", "speech_present", "no_speech",
               "audio_silent", "cta_equals", "media_type", "copy_language", "copy_mentions", "copy_must_not_mention", "max_played_seconds"]
PY_KINDS = {"cta_equals", "media_type", "copy_language", "max_played_seconds", "audio_silent", "speech_present", "no_speech"}

PARSE_SYSTEM = """You convert one advertising placement rule into atomic, checkable requirements on the ad creative.
Use only these kinds:
- visual_present / visual_absent: a thing that must / must not be visible in the creative (person, product, setting, framing, colour).
- onscreen_text_present / onscreen_text_absent: words that must / must not be legible IN THE PIXELS. Use these only when the
  rule says the text must be in the artwork / image / frames / played footage itself, or forbids a label on the artwork.
- text_anywhere: a headline, caption, message or wording that must be present, where the rule does not say it must be in the
  pixels; it is satisfied by the ad copy (caption) or by on-screen text.
- theme_match: the creative as a whole must be a particular version or carry a particular message/proposition
  (e.g. 'use the weekend retailer availability multipack video', 'the cost and capacity sizing guide message'); judged on copy
  and visuals together, choosing which version this ad is.
- speech_present / no_speech: spoken voice (presenter, voiceover) required / forbidden.
- audio_silent: the cut must have no audio at all (a 'silent cut').
- cta_equals: the button label (value = exact label, e.g. 'Learn More').
- media_type: value one of text_only, image, gallery (multi-card swipe), video.
- copy_language: value = language name the body copy must be in (e.g. Telugu, English).
- copy_mentions / copy_must_not_mention: wording the ad copy (caption) must / must not contain (target = the idea or phrase).
- max_played_seconds: value = maximum seconds of footage that may play.
window: 'played' = anywhere in the footage that actually played; 'opening' = within the first opening_seconds of the played footage.
Ignore instructions about budget, dates, test pricing, or who books the slot.
Make checks atomic: one property per check. Split compound requirements, e.g. 'a side-on view that makes the clip visible'
becomes 'side-on (profile) camera angle of the wearer' and 'blue open-ear clip visible on the ear'.
Keep every qualifier in the target (who, which colour, which angle, 'a person, not just a hand', 'legible', 'in the artwork itself').
Turn exclusions ('X cannot fill this', 'X is outside the placement', 'X is not approved', 'a caption alone does not establish Y')
into visual_absent / onscreen_text_absent checks for X, in addition to the positive requirement.
Prefer concrete, observable checks: when the rule says what disqualifies a version (e.g. 'no "for Financial Services" label'),
check that concrete thing rather than a vague positive like 'general edition'.
Use copy_mentions only when the rule explicitly requires the ad's text field (body copy / post text) to say something.
If the rule contains no creative requirement, return an empty list."""
PARSE_SCHEMA = {"type": "object", "properties": {"checks": {"type": "array", "items": {"type": "object", "properties": {
    "id": {"type": "string"}, "kind": {"type": "string", "enum": CHECK_KINDS}, "target": {"type": "string"},
    "window": {"type": "string", "enum": ["played", "opening"]}, "opening_seconds": {"type": ["number", "null"]},
    "value": {"type": ["string", "null"]}}, "required": ["id", "kind", "target", "window"]}}}, "required": ["checks"]}

OBS_SYSTEM = """You inspect an ad creative and report OBSERVATIONS ONLY. Do not judge whether a rule passes.
For each listed check, answer whether the 'look_for' item itself is present in the creative:
- observed: 'yes', 'no' or 'unclear' (use 'unclear' when the frames or audio do not let you tell).
- intervals_s: for video, every [start, end] in seconds from the start of the ORIGINAL video where that item itself is visible/audible; [] for images or when it is absent. Never give intervals for something else you saw instead.
- evidence: one short sentence quoting the exact on-screen text or describing the exact visual / audio detail you relied on.
For on-screen text, quote it exactly as it appears. For type 'on-screen text in the pixels' and 'visual', do not use the ad
copy as evidence. For 'the Ad copy text given above' judge only the copy. For 'text in the ad copy OR on screen' answer 'yes' when the wording appears in EITHER place, even if other text elsewhere
disagrees; judge only whether the described wording is there.
For 'overall message/version', answer 'yes' if this ad, taken as a whole, is that version or clearly carries that message.
Be literal and strict: answer 'yes' only if the item, with every qualifier in its description (angle, person vs hand,
colour, legibility, exact words), is directly visible in a frame. If something merely suggests it (a blurred background,
a partial view, a hand without a visible person) answer 'no' and say what you saw instead. Several look_for items may
describe mutually exclusive framings; judge each one independently against the frames.
Also fill 'shots': split the footage into shots and, for each, classify which way the main person faces relative to the
camera (toward_camera = we see the face from the front; side_profile = we see one side of the head, nose pointing left or
right; three_quarter = in between) and the framing. Use the frame times."""
OBS_SCHEMA = {"type": "object", "properties": {"observations": {"type": "array", "items": {"type": "object", "properties": {
    "id": {"type": "string"}, "observed": {"type": "string", "enum": ["yes", "no", "unclear"]},
    "intervals_s": {"type": "array", "items": {"type": "array", "items": {"type": "number"}}},
    "evidence": {"type": "string"}}, "required": ["id", "observed", "intervals_s", "evidence"]}},
    "shots": {"type": "array", "items": {"type": "object", "properties": {
        "start_s": {"type": "number"}, "end_s": {"type": "number"},
        "subject_facing": {"type": "string", "enum": ["toward_camera", "three_quarter", "side_profile", "away_from_camera", "no_person"]},
        "framing": {"type": "string", "enum": ["close_up", "medium", "wide", "product_only"]}},
        "required": ["start_s", "end_s", "subject_facing", "framing"]}},
    "audio": {"type": "object", "properties": {"speech_intervals_s": {"type": "array", "items": {"type": "array", "items": {"type": "number"}}},
                                               "music": {"type": "string", "enum": ["yes", "no", "unclear"]}}}},
    "required": ["observations"]}

# Which input to send for model-observed checks on video. Chosen from the pilot (see README).
VIDEO_MODE = {"default": "C4"}  # C = full video at default 1 fps, C4 = full video at 4 fps


def ffmpeg_exe() -> str:
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:  # noqa: BLE001
        return "ffmpeg"


def media_duration(path: Path) -> float | None:
    out = subprocess.run([ffmpeg_exe(), "-i", str(path)], capture_output=True, text=True).stderr
    m = re.search(r"Duration: (\d+):(\d+):(\d+\.\d+)", out)
    return int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3)) if m else None


ASR_CACHE = Path(__file__).resolve().parent.parent / "cache" / "asr"


def speech_segments(path: Path) -> list[dict] | None:
    """Local speech recognition (faster-whisper, CPU) over the whole file; cached per file hash.
    Returns segments [{start, end, text, no_speech_prob}] or None when ASR is unavailable."""
    import hashlib
    ASR_CACHE.mkdir(parents=True, exist_ok=True)
    h = hashlib.sha256(path.read_bytes()).hexdigest()[:16]
    f = ASR_CACHE / f"{h}.json"
    if f.exists():
        return json.loads(f.read_text())
    try:
        from faster_whisper import WhisperModel
    except Exception:  # noqa: BLE001
        return None
    global _WHISPER
    try:
        _WHISPER
    except NameError:
        _WHISPER = WhisperModel(os.environ.get("ASR_MODEL", "base"), device="cpu", compute_type="int8")
    segs, _ = _WHISPER.transcribe(str(path), vad_filter=True, word_timestamps=False, beam_size=1, temperature=0)
    out = [{"start": round(s.start, 2), "end": round(s.end, 2), "text": s.text.strip(), "no_speech_prob": round(s.no_speech_prob, 3)} for s in segs]
    f.write_text(json.dumps(out))
    return out


def speech_in_window(path: Path, lo: float, hi: float):
    """('yes'|'no'|'unknown', evidence). Speech is established only by recognised words with low no-speech probability."""
    mv = max_volume_db(path, lo, hi)
    if mv is None or mv <= -50:
        return "no", f"no audio above -50 dB in {lo:.2f}-{hi:.2f} s"
    segs = speech_segments(path)
    if segs is None:
        return "unknown", "audio present but no speech recogniser available"
    hits = [s for s in segs if s["end"] >= lo and s["start"] <= hi and s["no_speech_prob"] < 0.5 and len(s["text"].split()) >= 2]
    if hits:
        s0 = hits[0]
        return "yes", f"speech '{s0['text'][:80]}' at {s0['start']:.2f}-{s0['end']:.2f} s (ASR)"
    if any(s["end"] >= lo and s["start"] <= hi for s in segs):
        return "unknown", "low-confidence speech-like audio in window (ASR)"
    return "unknown", f"audio present (peak {mv:g} dB) but no recognised speech; music or effects cannot be ruled out"


def max_volume_db(path: Path, start: float, end: float) -> float | None:
    """Peak volume of the audio over [start, end]; None if the file has no audio stream."""
    out = subprocess.run([ffmpeg_exe(), "-ss", f"{start:.3f}", "-to", f"{end:.3f}", "-i", str(path), "-vn", "-af", "volumedetect",
                          "-f", "null", "-"], capture_output=True, text=True).stderr
    if "Audio:" not in out and "does not contain any stream" in out:
        return None
    m = re.search(r"max_volume: (-?\d+(?:\.\d+)?|-inf) dB", out)
    if not m:
        return None if "Audio:" not in out else -999.0
    return -999.0 if m.group(1) == "-inf" else float(m.group(1))


SCRIPTS = {"telugu": r"[\u0C00-\u0C7F]", "hindi": r"[\u0900-\u097F]", "marathi": r"[\u0900-\u097F]", "korean": r"[\uAC00-\uD7AF]",
           "vietnamese": r"[ăâđêôơưạảấầẩẫậắằẳẵặẹẻẽếềểễệỉịọỏốồổỗộớờởỡợụủứừửữựỳỵỷỹ]", "english": r"^[\x00-\x7F’“”–—…€£₹\s]+$"}


@dataclass
class CreativeCheck:
    rule_source: str
    rule_text: str
    check: dict
    result: str = "unknown"  # pass | fail | unknown
    evidence: str = ""
    method: str = ""


@dataclass
class PairCreative:
    ad_id: str
    scope_id: str
    window: tuple[float, float] | None
    checks: list[CreativeCheck] = field(default_factory=list)

    @property
    def status(self) -> str:
        if not self.checks:
            return "no_rule"
        if any(c.result == "fail" for c in self.checks):
            return "verified_fail"
        if all(c.result == "pass" for c in self.checks):
            return "verified_pass"
        return "unknown"

    def summary(self) -> str:
        bad = [c for c in self.checks if c.result != "pass"]
        if not bad:
            return "; ".join(f"{c.check['target']}: {c.evidence}" for c in self.checks)[:300]
        return "; ".join(f"{c.check['kind']} '{c.check['target']}' -> {c.result} ({c.evidence})" for c in bad)[:300]


# Sentences that say HOW to apply the rule (which asset, which window); Python already does this, so they are not checks.
APPLY_NOTES = re.compile(r"\s*(The approved package uses the delivered ad and its associated asset, caption, and CTA\.|"
                         r"Apply the limit to the footage that actually played in this placement\.|Check the media as served\.|"
                         r"A preview master is available for production reference\.)")


def rule_texts(ds: Dataset, req: dict, pm) -> list[tuple[str, str]]:
    out = []
    if pm.limit and not GENERIC.search(pm.limit["reason"]) and not TEST_SLOT.search(pm.limit["reason"]):
        out.append((pm.limit["limit_id"], APPLY_NOTES.sub("", BOILER.sub("", pm.limit["reason"])).strip()))
    m = re.search(r"Placement approval requires the shipped creative to use ([^.]+)\.", req["question"])
    if m:
        out.append((req["case_id"], f"The shipped creative must use {m.group(1)}."))
    return out


def played_window(ds: Dataset, pm) -> tuple[float, float] | None:
    segs = [s for d in pm.deliveries for s in ds.segments.get(d["delivery_id"], [])]
    if segs:
        return (min(s["segment_start_ms"] for s in segs) / 1000, max(s["segment_end_ms"] for s in segs) / 1000)
    ad = ds.ads[pm.ad_id]
    if ad["media_path"].endswith(".mp4"):
        d = media_duration(ds.root / ad["media_path"])
        return (0.0, d) if d else None
    return None


BATCH_PARSE_SCHEMA = {"type": "object", "properties": {"rules": {"type": "array", "items": {"type": "object", "properties": {
    "index": {"type": "integer"}, "checks": PARSE_SCHEMA["properties"]["checks"]}, "required": ["index", "checks"]}}}, "required": ["rules"]}

PARSE_STORE: dict[str, list[dict]] = {}
OBS_STORE: dict[str, dict] = {}  # ad_id -> {target: observation}
KIND_WORD = {"text_anywhere": "text in the ad copy OR on screen", "theme_match": "overall message/version of the whole ad (copy and visuals together)",
             "visual_present": "visual", "visual_absent": "visual", "onscreen_text_present": "on-screen text in the pixels",
             "onscreen_text_absent": "on-screen text", "speech_present": "spoken audio", "no_speech": "spoken audio",
             "copy_mentions": "the Ad copy text given above", "copy_must_not_mention": "the Ad copy text given above"}


def batch_parse(gem: Gemini, texts: list[str], chunk: int = 10) -> None:
    """Parse many rule texts per call (free tier allows few requests)."""
    def text_key(t):
        return gem.key_for("parse-text-v1", gem.model, PARSE_SYSTEM, t)
    for t in set(texts):  # per-text cache: results do not depend on how a run batched them
        hit = gem.cached(text_key(t))
        if hit is not None and t not in PARSE_STORE:
            PARSE_STORE[t] = hit["response"]["checks"]
            if gem.usage_log and hit.get("usage"):  # this text's share of the batch request that parsed it
                with open(gem.usage_log, "a", encoding="utf-8") as f:
                    f.write(json.dumps({**hit["usage"], "cached": True, "purpose": "rule_parse_batch(share)"}) + "\n")
    todo = sorted({t for t in texts if t not in PARSE_STORE})
    for i in range(0, len(todo), chunk):
        part = todo[i:i + chunk]
        body = "\n\n".join(f"RULE {j}:\n{t}" for j, t in enumerate(part))
        key = gem.key_for("parse-batch-v4", gem.model, PARSE_SYSTEM, BATCH_PARSE_SCHEMA, body)
        before = (gem.cached(key) or {}).get("usage")
        res = gem.generate_json(key=key, payload={"text": "Convert every rule below. Return one entry per RULE index.\n\n" + body},
                                system=PARSE_SYSTEM, schema=BATCH_PARSE_SCHEMA, purpose="rule_parse_batch", thinking="low")
        for r in (res or {}).get("rules", []):
            if 0 <= r["index"] < len(part):
                chks = r["checks"]
                for k, c in enumerate(chks):
                    c["id"] = f"c{k+1}"
                PARSE_STORE[part[r["index"]]] = chks
                bu = before or (gem.cached(key) or {}).get("usage") or {}
                share = {k: (round(v / len(part), 1) if isinstance(v, (int, float)) and k.endswith("tokens") else v) for k, v in bu.items()}
                (CACHE_DIR / f"{text_key(part[r['index']])}.json").write_text(json.dumps({"response": {"checks": chks}, "usage": share or None}), encoding="utf-8")


def batch_observe(gem: Gemini, ds: Dataset, ad_targets: dict[str, dict[str, str]], mode: str = "C4") -> None:
    """One observation call per creative covering every target any rule asks about (full timeline)."""
    for ad_id, targets in sorted(ad_targets.items()):
        ad = ds.ads[ad_id]
        checks = [{"id": f"t{i+1}", "kind": k, "target": t} for i, (t, k) in enumerate(sorted(targets.items()))]
        obs = observe(gem, ds, ad, None, checks, mode)
        if obs is None:
            continue
        by_id = {o["id"]: o for o in obs.get("observations", [])}
        OBS_STORE[ad_id] = {c["target"]: by_id.get(c["id"]) for c in checks}


CTA_LABELS = ["Learn More", "Book Now", "Request a demo", "Shop Now", "Install Now", "Sign Up", "Download", "Order Now",
              "Get Offer", "Apply Now", "Contact Us", "Get Quote", "Subscribe", "Watch More", "Send Message", "Play Game", "Get Started"]
PERSON_WORDS = re.compile(r"\b(rider|person|people|presenter|performer|wearer|woman|man|talent|cast|host|customer|shopper|driver|commuter)\b", re.I)
ANGLE_RULES = re.compile(r"side[- ]on|side profile|profile (view|angle|shot)|\(profile\)|forward[- ]facing|facing (the )?camera|toward(s)? (the )?camera", re.I)


def batch_observe_windows(gem: Gemini, ds: Dataset, groups: dict) -> None:
    """Frame backends: one call per (ad, played window) asking every target any rule needs, so
    mutually exclusive framings (e.g. side-on vs forward-facing) are judged on the same frames together."""
    for (ad_id, win), targets in sorted(groups.items(), key=lambda kv: (kv[0][0], str(kv[0][1]))):
        checks = [{"id": f"t{i+1}", "kind": k, "target": t} for i, (t, k) in enumerate(sorted(targets.items()))]
        obs = observe(gem, ds, ds.ads[ad_id], win, checks, "frames")
        if obs is None:
            continue
        by_id = {o["id"]: o for o in obs.get("observations", [])}
        OBS_STORE[(ad_id, win)] = {c["target"]: by_id.get(c["id"]) for c in checks}
        OBS_STORE[(ad_id, win)]["__shots__"] = obs.get("shots") or []


THEME_SYSTEM = """You compare the candidate ads for one placement. The placement requires the creative that uses a named version
or message. For each candidate, using its copy, CTA and images/frames together, answer whether it IS that version / carries that
message: 'yes', 'no' or 'unclear', with one short sentence of concrete evidence (quote copy or on-screen text, or name the visual).
Judge each candidate against the description; usually one candidate matches better than the others."""
THEME_SCHEMA = {"type": "object", "properties": {"ads": {"type": "array", "items": {"type": "object", "properties": {
    "ad_id": {"type": "string"}, "observed": {"type": "string", "enum": ["yes", "no", "unclear"]}, "evidence": {"type": "string"}},
    "required": ["ad_id", "observed", "evidence"]}}}, "required": ["ads"]}
THEME_STORE: dict = {}  # (case_id, target) -> {ad_id: {observed, evidence}}


def theme_compare(gem: Gemini, ds: Dataset, case_id: str, target: str, cands: list[tuple[str, tuple | None]]) -> None:
    """One side-by-side call per (case, required version): all candidate ads with copy + a few frames/images."""
    from .modal_api import extract_frame, frame_times
    images, text = [], [f"Required version / message: {target}", ""]
    for ad_id, win in cands:
        ad = ds.ads[ad_id]
        text.append(f"{ad_id}: copy {ad['ad_copy']!r}; CTA {ad['cta']!r}")
        paths = [ds.root / m.strip() for m in (ad["media_path"] or "").splitlines() if m.strip()]
        if paths and paths[0].suffix == ".mp4":
            dur = media_duration(paths[0]) or 0.0
            lo, hi = win or (0.0, dur)
            hi = min(hi, dur) if dur else hi
            for t in [lo + (hi - lo) * k / 4 for k in range(4)]:
                try:
                    images.append((f"{ad_id} frame at {t:.2f} s", extract_frame(paths[0], t, 480), "image/jpeg"))
                except Exception:  # noqa: BLE001
                    pass
        else:
            for i, p in enumerate(paths[:4]):
                images.append((f"{ad_id} image {i+1}", p.read_bytes(), "image/jpeg" if p.suffix.lower() in (".jpg", ".jpeg") else "image/png"))
    payload = {"text": "\n".join(text), "kind": "image", "images": images, "media": None}
    key = gem.key_for("theme-v1", gem.model, THEME_SYSTEM, THEME_SCHEMA, payload["text"], b"".join(b for _, b, _ in images))
    res = gem.generate_json(key=key, payload=payload, system=THEME_SYSTEM, schema=THEME_SCHEMA, purpose="theme_compare",
                            media_note=f"{case_id}:{len(cands)} ads")
    if res:
        THEME_STORE[(case_id, target)] = {a["ad_id"]: a for a in res.get("ads", [])}


def parse_rule(gem: Gemini, text: str) -> list[dict]:
    if text in PARSE_STORE:
        return PARSE_STORE[text]
    key = gem.key_for("parse-v3", gem.model, PARSE_SYSTEM, PARSE_SCHEMA, text)
    res = gem.generate_json(key=key, payload={"text": f"Rule:\n{text}"}, system=PARSE_SYSTEM,
                            schema=PARSE_SCHEMA, purpose="rule_parse", thinking="low")
    return (res or {}).get("checks", []) if res is not None else None


def _overlaps(intervals, lo, hi) -> bool:
    for iv in intervals or []:
        if len(iv) == 2 and iv[1] >= lo - 0.25 and iv[0] <= hi + 0.25:
            return True
    return False


def observe(gem: Gemini, ds: Dataset, ad: dict, window, checks: list[dict], mode: str) -> dict | None:
    paths = [ds.root / m.strip() for m in (ad["media_path"] or "").splitlines() if m.strip()]
    path = paths[0] if paths else None
    kind = "video" if path and path.suffix == ".mp4" else ("image" if path else "text")
    images = None
    if kind == "image" and len(paths) > 1:  # swipe gallery: every card, in order
        images = [(f"Card {i+1} of {len(paths)}", p.read_bytes(), "image/jpeg" if p.suffix.lower() in (".jpg", ".jpeg") else "image/png")
                  for i, p in enumerate(paths)]
    data = b"".join(p.read_bytes() for p in paths) if kind == "image" else (path.read_bytes() if path else b"")
    # always ask a positive presence question; Python applies any negation
    listing = [{"id": c["id"], "look_for": c["target"], "type": KIND_WORD.get(c["kind"], "visual")} for c in checks]
    ctx = (f"Ad copy: {ad['ad_copy']!r}\nCTA button: {ad['cta']!r}\nMedia: {kind}"
           + (f"\nThe placement played the original video from {window[0]:.2f} s to {window[1]:.2f} s; report times on the original timeline." if window and kind == "video" else "")
           + f"\nChecks:\n{json.dumps(listing, ensure_ascii=False)}")
    frames = None
    if kind == "video" and getattr(gem, "wants_frames", False):
        from .modal_api import extract_frame, frame_times
        dur = media_duration(path) or 0.0
        win = window or (0.0, dur)
        if dur:
            win = (min(win[0], max(0.0, dur - 0.1)), min(win[1], dur))
        frames = []
        for t in frame_times(win):
            for tt in (t, t - 0.15, t - 0.4):
                try:
                    frames.append((t, extract_frame(path, max(0.0, tt)))); break
                except Exception:  # noqa: BLE001  (timestamps at the very end of a file)
                    continue
        ctx += ("\nYou are given still frames sampled from the played window, each labelled with its time on the original video. "
                "There is no audio. Report intervals from the frame times where the item is visible.")
        mode = "frames"
    key = gem.key_for("obs-v7", gem.model, OBS_SYSTEM, OBS_SCHEMA, mode, ctx, data)

    if images:
        ctx += f"\nThe creative is a swipe gallery of {len(images)} cards shown in order; say which card shows each item."
    payload = {"text": ctx, "media": (path.read_bytes() if (kind == "image" and path) else (data or None)), "kind": kind,
               "fps": 4 if mode == "C4" else None, "frames": frames, "images": images,
               "mime": "image/jpeg" if path and path.suffix.lower() in (".jpg", ".jpeg") else "image/png"}
    return gem.generate_json(key=key, payload=payload, system=OBS_SYSTEM, schema=OBS_SCHEMA, purpose=f"observe_{kind}_{mode}",
                             thinking="low", media_note=f"{ad['ad_id']}:{kind}:{mode}")


def model_targets(ds: Dataset, req: dict, pm) -> list[tuple[str, str]]:
    """(target, kind) pairs that need a model observation for this pair, using parsed rules."""
    out = []
    for _, text in rule_texts(ds, req, pm):
        for c in PARSE_STORE.get(text) or []:
            if c["kind"] in PY_KINDS:
                continue
            if c["kind"] == "copy_language" and (c.get("value") or c["target"]).lower().split()[0] in SCRIPTS:
                continue
            out.append((c["target"], c["kind"]))
    return out


def check_pair(gem: Gemini, ds: Dataset, req: dict, pm, parse_cache: dict) -> PairCreative:
    ad = ds.ads[pm.ad_id]
    win = played_window(ds, pm)
    pc = PairCreative(pm.ad_id, pm.scope_id, win)
    model_checks = []
    for src, text in rule_texts(ds, req, pm):
        if text not in parse_cache:
            parse_cache[text] = parse_rule(gem, text)
        parsed = parse_cache[text]
        if parsed is None:
            pc.checks.append(CreativeCheck(src, text, {"id": "parse", "kind": "unparsed", "target": text[:80], "window": "played"},
                                           "unknown", "rule not parsed (model unavailable)", "none"))
            continue
        for c in parsed:
            cc = CreativeCheck(src, text, c)
            pc.checks.append(cc)
            kind, val = c["kind"], (c.get("value") or "")
            path = ds.root / ad["media_path"].splitlines()[0].strip() if ad["media_path"] else None
            if kind == "cta_equals":
                want = (val or "").strip().lower()
                if not want or want not in {x.lower() for x in CTA_LABELS}:
                    m = re.search("|".join(re.escape(x) for x in CTA_LABELS), (val or "") + " " + c["target"] + " " + cc.rule_text, re.I)
                    want = m.group(0).lower() if m else want
                got = (ad["cta"] or "").strip().lower()
                cc.result, cc.method = ("pass" if got == want else "fail"), "python"
                cc.evidence = f"served CTA is '{ad['cta']}'"
            elif kind == "media_type":
                mp = [m for m in (ad["media_path"] or "").splitlines() if m.strip()]
                got = "text_only" if not mp else ("video" if mp[0].endswith(".mp4") else ("gallery" if len(mp) > 1 else "image"))
                def fmt(w: str):
                    w = w.lower()
                    if re.search(r"no attached|caption[- ]only|text[- ]only|no (image|video|media)|send no", w): return "text_only"
                    if re.search(r"gallery|carousel|swipe", w): return "gallery"
                    if re.search(r"\bvideo\b|footage|clip|\bcut\b", w): return "video"
                    if re.search(r"\bimage\b|\bstill (image|frame|photo)\b|\bthe still\b|\btile\b|\bphoto\b|\brender\b", w): return "image"
                    return None
                # the rule's own words decide; the parser's coarse enum is used only if the rule names a format
                want = fmt(c["target"]) or (fmt(val or "") if fmt(cc.rule_text) else None)
                if want is None:
                    cc.result, cc.method, cc.evidence = "pass", "python", "rule names no media format (check not applicable)"
                    continue
                cc.result, cc.method, cc.evidence = ("pass" if got == want else "fail"), "python", f"served media is {got}"
            elif kind == "max_played_seconds":
                try:
                    lim = float(re.findall(r"\d+(?:\.\d+)?", val or c["target"])[0])
                except IndexError:
                    cc.result, cc.evidence = "unknown", "no number in rule"
                    continue
                if win is None:
                    cc.result, cc.evidence = ("pass" if not ad["media_path"].endswith(".mp4") else "unknown"), "no played-window record"
                else:
                    dur = win[1] - win[0]
                    cc.result, cc.method = ("pass" if dur <= lim + 0.05 else "fail"), "python"
                    cc.evidence = f"played {win[0]:.2f}-{win[1]:.2f} s = {dur:.2f} s vs max {lim:g} s"
            elif kind == "copy_language":
                lang = (val or c["target"]).lower().split()[0]
                pat = SCRIPTS.get(lang)
                if pat is None:
                    model_checks.append(cc); continue
                ok = bool(re.search(pat, ad["ad_copy"] or "")) if lang != "english" else bool(re.match(pat, ad["ad_copy"] or ""))
                cc.result, cc.method, cc.evidence = ("pass" if ok else "fail"), "python", f"body copy: {ad['ad_copy'][:80]!r}"
            elif kind in ("speech_present", "no_speech"):
                if not path or path.suffix != ".mp4":
                    seen, ev = "no", "no audio-capable media"
                else:
                    lo, hi = win or (0.0, media_duration(path) or 0.0)
                    if c.get("window") == "opening":
                        hi = min(hi, lo + float(c.get("opening_seconds") or 1.0))
                    seen, ev = speech_in_window(path, lo, hi)
                cc.method, cc.evidence = "python-ffmpeg+asr", ev
                if seen == "unknown":
                    cc.result = "unknown"
                elif kind == "speech_present":
                    cc.result = "pass" if seen == "yes" else "fail"
                else:
                    cc.result = "pass" if seen == "no" else "fail"
            elif kind == "audio_silent":
                if not path or path.suffix != ".mp4":
                    cc.result, cc.method, cc.evidence = "pass", "python", "no audio-capable media"
                    continue
                lo, hi = win or (0.0, media_duration(path) or 0.0)
                mv = max_volume_db(path, lo, hi)
                if mv is None or mv <= -50:
                    cc.result, cc.evidence = "pass", f"no audio above -50 dB in {lo:.2f}-{hi:.2f} s" + (" (no audio stream)" if mv is None else f" (peak {mv:g} dB)")
                else:
                    cc.result, cc.evidence = "fail", f"audio peaks at {mv:g} dB in {lo:.2f}-{hi:.2f} s"
                cc.method = "python-ffmpeg"
            else:
                model_checks.append(cc)
    if model_checks:
        kind = "video" if ad["media_path"].endswith(".mp4") else ("image" if ad["media_path"] else "text")
        mode = VIDEO_MODE.get(model_checks[0].check["kind"], VIDEO_MODE["default"]) if kind == "video" else "C"
        store = OBS_STORE.get(pm.ad_id, {}) if not getattr(gem, "wants_frames", False) else OBS_STORE.get((pm.ad_id, win), {})
        missing = [c for c in model_checks if c.check["target"] not in store]
        by_id, obs = {}, None
        if missing:
            obs = observe(gem, ds, ad, win, [c.check for c in missing], mode)
            by_id = {o["id"]: o for o in (obs or {}).get("observations", [])}
        shots = (store.get("__shots__") if store else None) or (obs.get("shots") if missing and obs else None) or []
        for cc in model_checks:
            o = store.get(cc.check["target"]) or by_id.get(cc.check["id"])
            th = THEME_STORE.get((req["case_id"], cc.check["target"]))
            if cc.check["kind"] == "theme_match" and th and pm.ad_id in th:
                o = {"observed": th[pm.ad_id]["observed"], "intervals_s": [], "evidence": th[pm.ad_id]["evidence"] + " (side-by-side comparison)"}
            ang = ANGLE_RULES.search(cc.check["target"])
            if ang and shots and kind == "video":
                # side-on needs a true profile; forward-facing means the face is seen from the front (frontal or three-quarter)
                want = {"side_profile"} if re.search(r"side|profile", ang.group(0), re.I) else {"toward_camera", "three_quarter"}
                lo, hi = win or (0.0, 1e9)
                hits = [sh for sh in shots if sh["subject_facing"] in want and sh["end_s"] >= lo - 0.25 and sh["start_s"] <= hi + 0.25]
                want = "/".join(sorted(want))
                neg = cc.check["kind"] in ("visual_absent",)
                cc.method = "model-shot-log+python"
                cc.evidence = (f"shot log: {want} at " + ", ".join(f"{h['start_s']:.2f}-{h['end_s']:.2f}s" for h in hits[:3])) if hits else \
                    "shot log: " + ", ".join(f"{sh['subject_facing']} {sh['start_s']:.2f}-{sh['end_s']:.2f}s" for sh in shots[:4])
                cc.result = ("fail" if hits else "pass") if neg else ("pass" if hits else "fail")
                continue
            cc.method = f"gemini:{mode}"
            if o is None:
                cc.result, cc.evidence = "unknown", "no observation (model unavailable or skipped)"
                continue
            seen, ivs = o["observed"], o.get("intervals_s") or []
            # person guard: a 'person' cue cannot pass on shots the shot log says contain no person (e.g. only a hand)
            if seen == "yes" and kind == "video" and shots and PERSON_WORDS.search(cc.check["target"]) \
                    and cc.check["kind"] in ("visual_present",):
                lo_, hi_ = win or (0.0, 1e9)
                spans = [(max(a, lo_), min(b, hi_)) for a, b in ivs if b >= lo_ and a <= hi_] or [(lo_, hi_)]
                in_w = [sh for sh in shots if any(sh["end_s"] >= a and sh["start_s"] <= b for a, b in spans)]
                if in_w and all(sh["subject_facing"] == "no_person" for sh in in_w):
                    seen = "no"
                    o = {**o, "evidence": o.get("evidence", "") + " [shot log: no person on screen in the window, so the person requirement is not met]"}
            lo, hi = win if (win and kind == "video") else (0.0, 1e9)
            if cc.check.get("window") == "opening" and kind == "video":
                hi = min(hi, lo + float(cc.check.get("opening_seconds") or 1.0))
            in_win = (kind != "video") or _overlaps(ivs, lo, hi)
            neg = cc.check["kind"] in ("visual_absent", "onscreen_text_absent", "no_speech", "copy_must_not_mention")
            where = f" at {', '.join(f'{a:.2f}-{b:.2f}s' for a, b in ivs[:3])}" if ivs else \
                (f" (frames checked {lo:.2f}-{min(hi, (win or (0, hi))[1]):.2f}s)" if kind == "video" else "")
            cc.evidence = f"{o.get('evidence', '')}{where}"[:240]
            no_time = cc.check["kind"] in ("theme_match", "text_anywhere", "copy_mentions", "copy_must_not_mention")
            if no_time:
                in_win = True
            if seen == "unclear" or (seen == "yes" and kind == "video" and not ivs and not neg and not no_time):
                cc.result = "unknown"
            elif seen == "yes":
                cc.result = ("fail" if in_win else "pass") if neg else ("pass" if in_win else "fail")
                if not neg and not in_win:
                    cc.evidence += f" (outside window {lo:.2f}-{hi:.2f}s)"
            else:
                cc.result = "pass" if neg else "fail"
    return pc
