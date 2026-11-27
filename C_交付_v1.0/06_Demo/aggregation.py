# -*- coding: utf-8 -*-
"""风险聚合：最近 3 轮加权 + L3 单轮触发 + 等级只升不降。"""
from __future__ import annotations

LABELS = ("L0", "L1", "L2", "L3")
RANK = {lab: i for i, lab in enumerate(LABELS)}


def _normalize(probs: dict[str, float]) -> dict[str, float]:
    total = sum(probs.get(k, 0.0) for k in LABELS) or 1.0
    return {k: probs.get(k, 0.0) / total for k in LABELS}


def aggregate(history: list[dict], current: dict) -> dict:
    """history: 之前的轮次（旧→新）；current: 本轮 {label, probs}。

    权重：当前 0.5，前一轮 0.25，前两轮 0.25。
    - 当前轮 label=L3：立即判 L3，不等窗口；
    - 否则 L0–L2 取加权 argmax；
    - 同一会话等级只升不降。
    """
    window = list(history[-2:]) + [current]
    if len(window) == 3:
        weights = [0.25, 0.25, 0.5]
    elif len(window) == 2:
        weights = [0.25, 0.5]
    else:
        weights = [1.0]

    weighted = {k: 0.0 for k in LABELS}
    for turn, weight in zip(window, weights):
        probs = _normalize(turn.get("probs", {}))
        for k in LABELS:
            weighted[k] += weight * probs[k]
    weighted = _normalize(weighted)

    if current.get("label") == "L3":
        turn_label = "L3"
    else:
        turn_label = max(("L0", "L1", "L2"), key=lambda k: weighted[k])

    prev_max = "L0"
    for turn in history:
        lab = turn.get("label", "L0")
        if RANK.get(lab, 0) > RANK[prev_max]:
            prev_max = lab
    final_label = turn_label if RANK[turn_label] >= RANK[prev_max] else prev_max

    return {
        "label": final_label,
        "turn_label": turn_label,
        "probs": weighted,
        "risk_score": max(weighted["L2"], weighted["L3"]),
        "window_size": len(window),
    }
