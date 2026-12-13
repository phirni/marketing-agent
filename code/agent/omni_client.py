"""Backend 'modal': the self-hosted Qwen3-Omni deployment in serving/modal_omni.py.

Same interface, cache and usage log as agent.gemini.Gemini, so the agent code does not
care which backend runs. Select with --backend modal (or env LLM_BACKEND=modal).
Model id recorded in cache keys and usage = env OMNI_MODEL (must match the deployment).
"""
from __future__ import annotations

import json
import os
import time

from .gemini import CACHE_DIR, Gemini

APP = os.environ.get("OMNI_APP", "orchestrate-creative-omni")


class ModalOmni(Gemini):
    def __init__(self, model: str | None = None, usage_log=None, offline: bool = False):
        super().__init__(model=model or os.environ.get("OMNI_MODEL", "Qwen/Qwen3-Omni-30B-A3B-Instruct"), usage_log=usage_log, offline=offline)
        self._cls = None

    def remote(self):
        if self._cls is None:
            import modal
            self._cls = modal.Cls.from_name(APP, "Omni")()
        return self._cls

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
        item = {"system": system, "text": payload["text"], "media": payload.get("media"), "kind": payload.get("kind", "text"),
                "fps": payload.get("fps") or 2.0, "schema": schema}
        for attempt in range(3):
            t0 = time.time()
            out = self.remote().observe.remote([item])[0]
            lat = time.time() - t0
            usage = {"model": self.model, "backend": "modal", "purpose": purpose, "latency_s": round(lat, 2),
                     "input_tokens": out["usage"]["input_tokens"], "output_tokens": out["usage"]["output_tokens"],
                     "thinking_tokens": 0, "total_tokens": out["usage"]["input_tokens"] + out["usage"]["output_tokens"],
                     "media": media_note, "key": key, "ts": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
            self.stats["live_calls"] += 1
            if self.usage_log:
                with open(self.usage_log, "a", encoding="utf-8") as f:
                    f.write(json.dumps(usage) + "\n")
            if out["json"] is not None:
                (CACHE_DIR / f"{key}.json").write_text(json.dumps({"response": out["json"], "usage": usage}, indent=1), encoding="utf-8")
                return out["json"]
        return None
