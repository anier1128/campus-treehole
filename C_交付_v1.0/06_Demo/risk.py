# -*- coding: utf-8 -*-
"""风险识别适配层：统一封装 B 的 RiskPredictor。

设计要点：
- 首次调用加载 RoBERTa，之后复用（lru_cache）；
- 模型不可用时自动降级到 B 的规则版，再不可用则用本地兜底规则；
- 对外只暴露 classify(text) -> {label, probs, backend, latency_ms}。
"""
from __future__ import annotations

import re
import sys
import time
from functools import lru_cache

from config import B_DIR, MODEL_DIR, TAU

LABELS = ("L0", "L1", "L2", "L3")


class LocalRulePredictor:
    """最后的兜底：没有 torch/transformers 时也能演示。"""

    L3 = ("今晚", "已经决定", "准备好了", "遗书", "告别", "正在伤害自己", "结束生命")
    L2 = ("活着没意思", "不想活", "消失", "一觉不醒", "不存在更好", "想死", "轻生")
    L1 = ("失眠", "睡不着", "好累", "撑不住", "焦虑", "自责", "吃不下", "没动力")

    def classify(self, text: str) -> dict:
        def hit(words):
            return any(w in text for w in words)

        if hit(self.L3):
            label = "L3"
        elif hit(self.L2):
            label = "L2"
        elif hit(self.L1):
            label = "L1"
        else:
            label = "L0"
        probs = {"L0": 0.05, "L1": 0.05, "L2": 0.05, "L3": 0.05}
        probs[label] = 0.85
        return {"label": label, "probs": probs}


@lru_cache(maxsize=1)
def get_predictor():
    """返回 (predictor, backend_name)。只加载一次。"""
    if str(B_DIR) not in sys.path:
        sys.path.insert(0, str(B_DIR))
    try:
        from risk_api.predictor import RiskPredictor  # type: ignore

        try:
            return RiskPredictor(model_dir=MODEL_DIR, tau=TAU), "model"
        except Exception:
            return RiskPredictor(tau=TAU), "rule"
    except Exception:
        return LocalRulePredictor(), "local_rule"


def classify(text: str) -> dict:
    text = (text or "").strip()
    t0 = time.time()
    predictor, backend = get_predictor()
    out = predictor.classify(text)
    probs = {k: float(out.get("probs", {}).get(k, 0.0)) for k in LABELS}
    total = sum(probs.values()) or 1.0
    probs = {k: v / total for k, v in probs.items()}
    label = out.get("label", "L0")
    if label not in LABELS:
        label = max(LABELS, key=probs.get)
    return {
        "label": label,
        "probs": probs,
        "backend": backend,
        "latency_ms": round((time.time() - t0) * 1000, 1),
    }


def warmup() -> dict:
    """提前加载模型，避免第一次点击等 4 秒。"""
    return classify("你好")


def backend_label() -> str:
    _, backend = get_predictor()
    return {"model": "RoBERTa 微调模型", "rule": "B1 规则版", "local_rule": "本地兜底规则"}[backend]
