"""Backend 'modal-api': a Modal shared Endpoint (OpenAI-compatible, per-token billing).

Config (env):
  MODAL_ENDPOINT_URL        e.g. https://<workspace>--ep-creative-obs-server.us-west.modal.direct
  MODAL_ENDPOINT_MODEL      model id served by the endpoint (default Qwen/Qwen4-35B-A3B)
  MODAL_PROXY_TOKEN_ID / MODAL_PROXY_TOKEN_SECRET   proxy token, or the JSON file
                            ~/.config/orchestrate/modal_proxy.json written by
                            `modal workspace proxy-tokens create --json` (never inside the repo)
The endpoint accepts text + images, not video or audio. Videos are sent as timestamped
keyframes sampled over the played window (denser at the start of the window), and audio
rules are decided in Python with ffmpeg (see agent/creative_rules.py).
"""
from __future__ import annotations

import base64
import json
import os
import re
import subprocess
import tempfile
import time
from pathlib import Path

from .gemini import CACHE_DIR, Gemini, QuotaExhausted

DEFAULT_URL = "https://cherieaadya--ep-creative-obs-server.us-west.modal.direct"
DEFAULT_MODEL = "Qwen/Qwen4-35B-A3B"


def _auth() -> str:
    tid, sec = os.environ.get("MODAL_PROXY_TOKEN_ID"), os.environ.get("MODAL_PROXY_TOKEN_SECRET")
    if tid and sec:
        return f"{tid}.{sec}"
    f = Path.home() / ".config/orchestrate/modal_proxy.json"
    if f.exists():
        d = json.loads(f.read_text())
        return f"{d['Modal-Key']}.{d['Modal-Secret']}"
    raise RuntimeError("Modal proxy token not configured (MODAL_PROXY_TOKEN_ID/SECRET)")


def frame_times(window: tuple[float, float], dense_s: float = 2.0, dense_step: float = 0.25, step: float = 0.5,
                max_frames: int = 36) -> list[float]:
    """Timestamps inside the played window: every dense_step s for the first dense_s s, then every step s."""
    lo, hi = window
    ts, t = [], lo
    while t < min(hi, lo + dense_s) - 1e-6:
        ts.append(round(t, 3)); t += dense_step
    while t < hi - 0.05:
        ts.append(round(t, 3)); t += step
    if hi - lo > 0.3:
        ts.append(round(max(lo, hi - 0.1), 3))  # last played frame
    if len(ts) > max_frames:  # thin the sparse part, keep the dense opening
        head = [x for x in ts if x < lo + dense_s]
        tail = [x for x in ts if x >= lo + dense_s]
        k = max(1, len(tail) // max(1, max_frames - len(head)))
        ts = head + tail[::k]
    return sorted(set(ts))


def extract_frame(path: Path, t: float, width: int = 640) -> bytes:
    from .creative_rules import ffmpeg_exe
    with tempfile.NamedTemporaryFile(suffix=".jpg") as f:
        subprocess.run([ffmpeg_exe(), "-y", "-loglevel", "error", "-ss", f"{t:.3f}", "-i", str(path), "-frames:v", "1",
                        "-vf", f"scale={width}:-2", "-q:v", "4", f.name], check=True)
        return Path(f.name).read_bytes()


class ModalAPI(Gemini):
    """Same cache / usage-log / offline contract as agent.gemini.Gemini."""
    wants_frames = True  # videos go in as timestamped keyframes from the played window

    def __init__(self, model: str | None = None, usage_log=None, offline: bool = False):
        super().__init__(model=model or os.environ.get("MODAL_ENDPOINT_MODEL", DEFAULT_MODEL), usage_log=usage_log, offline=offline)
        self.url = os.environ.get("MODAL_ENDPOINT_URL", DEFAULT_URL).rstrip("/")
        self.max_wait_s = float(os.environ.get("MODAL_MAX_WAIT_S", "900"))

    def _messages(self, payload: dict, system: str, schema: dict) -> list[dict]:
        content = [{"type": "text", "text": payload["text"]}]
        if payload.get("kind") == "video" and payload.get("frames"):
            for t, jpg in payload["frames"]:
                content.append({"type": "text", "text": f"Frame at t={t:.2f} s:"})
                content.append({"type": "image_url", "image_url": {"url": "data:image/jpeg;base64," + base64.b64encode(jpg).decode()}})
        elif payload.get("kind") == "image" and payload.get("images"):
            for label, b, mime in payload["images"]:
                content.append({"type": "text", "text": label + ":"})
                content.append({"type": "image_url", "image_url": {"url": f"data:{mime};base64," + base64.b64encode(b).decode()}})
        elif payload.get("kind") == "image" and payload.get("media"):
            mime = payload.get("mime", "image/jpeg")
            content.append({"type": "image_url", "image_url": {"url": f"data:{mime};base64," + base64.b64encode(payload["media"]).decode()}})
        content.append({"type": "text", "text": "Return only JSON matching this schema:\n" + json.dumps(schema)})
        return [{"role": "system", "content": system}, {"role": "user", "content": content}]

    def generate_json(self, *, key: str, payload: dict, system: str, schema: dict, purpose: str, thinking=None, media_note: str = ""):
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
        import httpx
        body = {"model": self.model, "messages": self._messages(payload, system, schema), "temperature": 0, "max_tokens": 8000,
                "response_format": {"type": "json_schema", "json_schema": {"name": "out", "schema": schema}},
                "chat_template_kwargs": {"enable_thinking": False}, "seed": 1234}
        headers = {"Authorization": f"Bearer {_auth()}", "Content-Type": "application/json"}
        start, delay, attempt = time.time(), 5.0, 0
        while True:
            attempt += 1
            t0 = time.time()
            try:
                r = httpx.post(f"{self.url}/v1/chat/completions", json=body, headers=headers, timeout=300)
            except httpx.HTTPError as e:
                r, err = None, str(e)
            if r is not None and r.status_code == 200:
                break
            err = f"HTTP {r.status_code}: {r.text[:200]}" if r is not None else err
            if r is not None and r.status_code == 400 and "response_format" in r.text and "response_format" in body:
                body.pop("response_format")  # fall back to prompt-only JSON
                continue
            if time.time() - start > self.max_wait_s or attempt > 30:
                raise QuotaExhausted(f"endpoint not available after {attempt} attempts: {err}")
            time.sleep(delay); delay = min(delay * 1.6, 60)
        lat = time.time() - t0
        d = r.json()
        txt = d["choices"][0]["message"].get("content") or ""
        u = d.get("usage") or {}
        usage = {"model": self.model, "backend": "modal-api", "purpose": purpose, "latency_s": round(lat, 2),
                 "input_tokens": u.get("prompt_tokens", 0), "output_tokens": u.get("completion_tokens", 0),
                 "thinking_tokens": (u.get("completion_tokens_details") or {}).get("reasoning_tokens", 0) or 0,
                 "total_tokens": u.get("total_tokens", 0), "attempts": attempt, "media": media_note, "key": key,
                 "ts": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
        self.stats["live_calls"] += 1
        if self.usage_log:
            with open(self.usage_log, "a", encoding="utf-8") as f:
                f.write(json.dumps(usage) + "\n")
        parsed = None
        try:
            parsed = json.loads(txt)
        except json.JSONDecodeError:
            m = re.search(r"\{.*\}", txt, re.S)
            if m:
                try:
                    parsed = json.loads(m.group(0))
                except json.JSONDecodeError:
                    parsed = None
        if parsed is not None:
            (CACHE_DIR / f"{key}.json").write_text(json.dumps({"response": parsed, "usage": usage}, indent=1), encoding="utf-8")
        return parsed
