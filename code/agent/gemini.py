"""Thin Gemini client: JSON-schema output, disk cache, usage log, quota-safe.

- Model ID: env GEMINI_MODEL (default below) or the `model` argument.
- Key: env GEMINI_API_KEY, else the Lor secure-paste helper if present. Never logged.
- Cache: every successful response is stored under code/cache/gemini/<key>.json, keyed by
  (model, prompt version, schema, input bytes hash). Re-runs reuse it, which makes a run
  resumable after a quota stop and makes reruns deterministic.
- Usage: one JSON line per *live* call appended to the run's usage log (tokens, latency).
- Quota: 429 / RESOURCE_EXHAUSTED is retried with backoff (honouring retry delay hints);
  a daily-quota error raises QuotaExhausted so the caller can stop cleanly and resume later.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
import threading
import time
from pathlib import Path

DEFAULT_MODEL = "gemini-3.8-flash"
CACHE_DIR = Path(__file__).resolve().parent.parent / "cache" / "gemini"
MIN_INTERVAL_S = float(os.environ.get("GEMINI_MIN_INTERVAL_S", "6.5"))  # free tier: ~10 requests/minute


class QuotaExhausted(RuntimeError):
    pass


def api_key() -> str | None:
    k = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
    if k:
        return k
    helper = Path.home() / ".lor/extensions/secure-paste/secret"
    if helper.exists():
        try:
            out = subprocess.run([str(helper), "GEMINI_API_KEY"], capture_output=True, text=True, timeout=20)
            return out.stdout.strip() or None
        except Exception:  # noqa: BLE001
            return None
    return None


class Gemini:
    def __init__(self, model: str | None = None, usage_log: Path | None = None, offline: bool = False):
        self.model = model or os.environ.get("GEMINI_MODEL", DEFAULT_MODEL)
        self.usage_log = usage_log
        self.offline = offline  # cache-only: never call the API
        self._client = None
        self._last = 0.0
        self._lock = threading.Lock()
        self.stats = {"live_calls": 0, "cache_hits": 0, "misses_offline": 0}
        CACHE_DIR.mkdir(parents=True, exist_ok=True)

    def client(self):
        if self._client is None:
            from google import genai
            key = api_key()
            if not key:
                raise RuntimeError("GEMINI_API_KEY not available")
            self._client = genai.Client(api_key=key)
        return self._client

    @staticmethod
    def key_for(*parts) -> str:
        h = hashlib.sha256()
        for p in parts:
            h.update(p if isinstance(p, bytes) else json.dumps(p, sort_keys=True, default=str).encode())
            h.update(b"\x00")
        return h.hexdigest()[:24]

    def cached(self, key: str) -> dict | None:
        f = CACHE_DIR / f"{key}.json"
        return json.loads(f.read_text()) if f.exists() else None

    @staticmethod
    def to_parts(payload: dict):
        from google.genai import types
        ps = [types.Part.from_text(text=payload["text"])]
        if payload.get("media") and payload.get("kind") == "video":
            p = types.Part.from_bytes(data=payload["media"], mime_type="video/mp4")
            if payload.get("fps"):
                p.video_metadata = types.VideoMetadata(fps=payload["fps"])
            ps.append(p)
        elif payload.get("images"):
            for label, b, mime in payload["images"]:
                ps.append(types.Part.from_text(text=label + ":"))
                ps.append(types.Part.from_bytes(data=b, mime_type=mime))
        elif payload.get("media") and payload.get("kind") == "image":
            ps.append(types.Part.from_bytes(data=payload["media"], mime_type=payload.get("mime", "image/jpeg")))
        return ps

    def generate_json(self, *, key: str, payload: dict, system: str, schema: dict, purpose: str, thinking: str | None = "low",
                      media_note: str = "") -> dict | None:
        """Return parsed JSON (from cache or a live call). None when offline and not cached."""
        hit = self.cached(key)
        if hit is not None:
            self.stats["cache_hits"] += 1
            if self.usage_log and hit.get("usage"):
                with open(self.usage_log, "a", encoding="utf-8") as f:
                    f.write(json.dumps({**hit["usage"], "cached": True, "purpose": purpose}) + "\n")
            return hit["response"]
        if self.offline:
            self.stats["misses_offline"] += 1
            return None
        from google.genai import types
        cfg = dict(system_instruction=system, response_mime_type="application/json", response_json_schema=schema, temperature=0)
        if thinking:
            cfg["thinking_config"] = types.ThinkingConfig(thinking_level=thinking)
        parts = self.to_parts(payload)
        delay = 10.0
        for attempt in range(6):
            with self._lock:
                wait = self._last + MIN_INTERVAL_S - time.time()
                if wait > 0:
                    time.sleep(wait)
                self._last = time.time()
            t0 = time.time()
            try:
                resp = self.client().models.generate_content(
                    model=self.model, contents=[types.Content(role="user", parts=parts)],
                    config=types.GenerateContentConfig(**cfg))
            except Exception as e:  # noqa: BLE001
                msg = str(e)
                if "RESOURCE_EXHAUSTED" in msg or "429" in msg:
                    if re.search(r"per ?day|PerDay|daily", msg, re.I):
                        raise QuotaExhausted(f"daily quota reached for {self.model}") from None
                    m = re.search(r"retry(?:Delay|_delay)?['\"]?:?\s*['\"]?(\d+(?:\.\d+)?)s", msg)
                    time.sleep(float(m.group(1)) + 1 if m else delay)
                    delay = min(delay * 2, 120)
                    continue
                if any(c in msg for c in ("500", "503", "UNAVAILABLE", "DEADLINE")):
                    time.sleep(delay); delay = min(delay * 2, 120)
                    continue
                raise
            lat = time.time() - t0
            u = resp.usage_metadata
            usage = {"model": self.model, "purpose": purpose, "latency_s": round(lat, 2),
                     "input_tokens": u.prompt_token_count or 0, "output_tokens": u.candidates_token_count or 0,
                     "thinking_tokens": u.thoughts_token_count or 0, "total_tokens": u.total_token_count or 0,
                     "input_by_modality": {str(d.modality).split(".")[-1]: d.token_count for d in (u.prompt_tokens_details or [])},
                     "media": media_note, "key": key, "ts": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
            try:
                parsed = json.loads(resp.text or "")
            except json.JSONDecodeError:
                parsed = None
            self.stats["live_calls"] += 1
            if self.usage_log:
                with open(self.usage_log, "a", encoding="utf-8") as f:
                    f.write(json.dumps(usage) + "\n")
            if parsed is None:
                if attempt < 2:
                    continue
                return None
            (CACHE_DIR / f"{key}.json").write_text(json.dumps({"response": parsed, "usage": usage}, indent=1), encoding="utf-8")
            return parsed
        raise QuotaExhausted("repeated rate limiting; resume later")
