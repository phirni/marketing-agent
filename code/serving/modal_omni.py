"""Self-hosted creative-observation model on Modal: Qwen3-Omni (video + audio in, JSON out).

Deploy:  modal deploy serving/modal_omni.py          (needs MODAL_TOKEN_ID / MODAL_TOKEN_SECRET)
Smoke:   modal run serving/modal_omni.py              (one tiny text request)
The agent calls `Omni.observe` through modal.Cls.from_name (see agent/llm.py, backend "modal").

Model ID is configurable with env OMNI_MODEL at deploy time. Weights are cached in a
Modal Volume so only the first cold start downloads them. The container scales to zero
after OMNI_IDLE_S seconds idle, so an unused deployment costs nothing.
"""
from __future__ import annotations

import json
import os
import re

import modal

MODEL = os.environ.get("OMNI_MODEL", "Qwen/Qwen3-Omni-30B-A3B-Instruct")
GPU = os.environ.get("OMNI_GPU", "H100")
IDLE_S = int(os.environ.get("OMNI_IDLE_S", "300"))

image = (
    modal.Image.debian_slim(python_version="3.12")
    .apt_install("ffmpeg", "git")
    .pip_install("vllm==0.35.0", "qwen-omni-utils", "librosa", "soundfile", "huggingface_hub[hf_transfer]")
    .env({"HF_HUB_ENABLE_HF_TRANSFER": "1", "HF_HOME": "/cache/hf", "VLLM_USE_V1": "1"})
)
cache = modal.Volume.from_name("omni-hf-cache", create_if_missing=True)
app = modal.App("orchestrate-creative-omni", image=image)


def _json_from(text: str):
    text = text.strip()
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        m = re.search(r"\{.*\}", text, re.S)
        if m:
            try:
                return json.loads(m.group(0))
            except json.JSONDecodeError:
                return None
    return None


@app.cls(gpu=GPU, volumes={"/cache": cache}, timeout=3600, scaledown_window=IDLE_S, max_containers=1)
class Omni:
    @modal.enter()
    def load(self):
        import torch
        from transformers import Qwen3OmniMoeProcessor
        from vllm import LLM
        self.llm = LLM(model=MODEL, trust_remote_code=True, gpu_memory_utilization=0.92,
                       tensor_parallel_size=max(1, torch.cuda.device_count()),
                       limit_mm_per_prompt={"image": 1, "video": 1, "audio": 1}, max_num_seqs=8,
                       max_model_len=32768, seed=1234)
        self.processor = Qwen3OmniMoeProcessor.from_pretrained(MODEL)
        cache.commit()

    @modal.method()
    def observe(self, items: list[dict]) -> list[dict]:
        """items: {system, text, media (bytes|None), kind: video|image|text, fps, schema} -> {text, json, usage}"""
        import tempfile
        import time

        from qwen_omni_utils import process_mm_info
        from vllm import SamplingParams
        inputs, metas = [], []
        for it in items:
            content = []
            use_audio = False
            if it.get("media") and it["kind"] in ("video", "image"):
                suffix = ".mp4" if it["kind"] == "video" else ".jpg"
                f = tempfile.NamedTemporaryFile(suffix=suffix, delete=False)
                f.write(it["media"]); f.close()
                if it["kind"] == "video":
                    content.append({"type": "video", "video": f.name, "fps": float(it.get("fps") or 2.0)})
                    use_audio = True
                else:
                    content.append({"type": "image", "image": f.name})
            content.append({"type": "text", "text": it["text"] + "\n\nReturn only JSON matching this schema:\n" + json.dumps(it["schema"])})
            messages = [{"role": "system", "content": [{"type": "text", "text": it["system"]}]}, {"role": "user", "content": content}]
            prompt = self.processor.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
            audios, images, videos = process_mm_info(messages, use_audio_in_video=use_audio)
            mm = {}
            if images is not None: mm["image"] = images
            if videos is not None: mm["video"] = videos
            if audios is not None: mm["audio"] = audios
            inputs.append({"prompt": prompt, "multi_modal_data": mm, "mm_processor_kwargs": {"use_audio_in_video": use_audio}})
            metas.append(it)
        params = []
        for it in metas:
            kw = dict(temperature=0.0, max_tokens=2048, seed=1234)
            try:  # structured output when this vLLM supports it
                from vllm.sampling_params import StructuredOutputsParams
                kw["structured_outputs"] = StructuredOutputsParams(json=it["schema"])
            except Exception:  # noqa: BLE001
                pass
            params.append(SamplingParams(**kw))
        t0 = time.time()
        outs = self.llm.generate(inputs, sampling_params=params)
        lat = time.time() - t0
        res = []
        for o in outs:
            txt = o.outputs[0].text
            res.append({"text": txt, "json": _json_from(txt),
                        "usage": {"input_tokens": len(o.prompt_token_ids), "output_tokens": len(o.outputs[0].token_ids),
                                  "batch_latency_s": round(lat, 2), "batch_size": len(outs)}})
        return res


@app.local_entrypoint()
def smoke():
    out = Omni().observe.remote([{"system": "You answer in JSON.", "text": "Say ok.", "media": None, "kind": "text",
                                  "schema": {"type": "object", "properties": {"ok": {"type": "boolean"}}, "required": ["ok"]}}])
    print(out)
