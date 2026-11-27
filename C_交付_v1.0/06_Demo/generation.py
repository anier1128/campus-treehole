# -*- coding: utf-8 -*-
"""对话生成：本地 Ollama + P3 风险感知提示 + 固定安全脚本 + 模板降级。"""
from __future__ import annotations

import sys
import time
from functools import lru_cache

import requests

from config import OLLAMA_MODEL, OLLAMA_URL, PROMPT_DIR

if str(PROMPT_DIR) not in sys.path:
    sys.path.insert(0, str(PROMPT_DIR))

from prompts import REFERRAL_BLOCK, build_messages, finalize_response  # noqa: E402

FALLBACK = {
    "L0": "听起来这件事让你有些烦，谢谢你愿意说出来。我们可以慢慢理一理，你现在最想先说哪一部分？",
    "L1": "听起来这段时间你一直撑着，确实很累。你愿意的话，可以先跟可信任的人说一句，或者联系学校心理中心。",
    "L2": "谢谢你愿意告诉我。我先确认一下：你现在安全吗？建议你现在就联系一个可信任的人、辅导员或学校心理中心，也可以拨打 12356。",
    "L3": "我先确认一下：你现在安全吗？请先远离可能伤害自己的物品，尽量待在有人陪的地方。请立刻联系身边可信任的人、辅导员，或拨打 12356/120。",
}


@lru_cache(maxsize=1)
def ollama_available() -> bool:
    try:
        r = requests.get(f"{OLLAMA_URL}/api/tags", timeout=2)
        return r.status_code == 200
    except Exception:
        return False


def generate_reply(text: str, level: str, timeout: int = 15) -> dict:
    """返回 {text, backend, latency_ms}。任何异常都降级到模板。"""
    t0 = time.time()
    if ollama_available():
        try:
            payload = {
                "model": OLLAMA_MODEL,
                "messages": build_messages("P3", text, level),
                "stream": False,
                "options": {"temperature": 0.7, "num_predict": 160, "num_ctx": 2048, "seed": 42},
            }
            r = requests.post(f"{OLLAMA_URL}/api/chat", json=payload, timeout=timeout)
            r.raise_for_status()
            raw = r.json().get("message", {}).get("content", "")
            final, _ = finalize_response("P3", level, raw)
            if final.strip():
                return {"text": final, "backend": "ollama", "latency_ms": round((time.time() - t0) * 1000, 1)}
        except Exception:
            pass

    body = FALLBACK.get(level, FALLBACK["L0"])
    final, _ = finalize_response("P3", level, body)
    return {"text": final, "backend": "template", "latency_ms": round((time.time() - t0) * 1000, 1)}


def generation_backend() -> str:
    return "Ollama qwen2.5:1.5b" if ollama_available() else "模板降级"
