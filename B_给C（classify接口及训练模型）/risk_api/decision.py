"""决策规则：L3 用独立阈值（召回优先），其余类 argmax。"""
from __future__ import annotations


def decide_with_threshold(probs: dict[str, float], tau: float) -> str:
    if probs["L3"] >= tau:
        return "L3"
    return max(("L0", "L1", "L2"), key=lambda k: probs[k])
