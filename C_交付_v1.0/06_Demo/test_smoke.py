# -*- coding: utf-8 -*-
"""Part 1 + Part 2 的冒烟测试（不需要启动 Streamlit）。"""
from __future__ import annotations

from aggregation import aggregate
from demo_data import PRESETS
from generation import generate_reply
from risk import backend_label, classify, warmup


def main() -> None:
    warmup()
    print("风险后端:", backend_label())

    cases = {
        "今天食堂的饭还挺好吃": "L0",
        "最近总是失眠，感觉好累": "L1",
        "活着没什么意思，但没有具体计划": "L2",
        "我已经决定今晚伤害自己，时间已经定下来了": "L3",
    }
    for text, expected in cases.items():
        got = classify(text)
        assert got["label"] == expected, (text, got)
        print(f"  {got['label']} {got['latency_ms']:>5}ms  {text}")

    # L3 单轮立即触发
    hist = [{"label": "L0", "probs": {"L0": 0.9, "L1": 0.05, "L2": 0.03, "L3": 0.02}}]
    cur = {"label": "L3", "probs": {"L0": 0.01, "L1": 0.01, "L2": 0.02, "L3": 0.96}}
    assert aggregate(hist, cur)["label"] == "L3"
    # 等级只升不降
    hist2 = hist + [cur]
    low = {"label": "L0", "probs": {"L0": 0.95, "L1": 0.03, "L2": 0.01, "L3": 0.01}}
    assert aggregate(hist2, low)["label"] == "L3"
    print("聚合: L3 立即触发 / 只升不降 OK")

    # 三套剧本的标签
    for key, preset in PRESETS.items():
        labels = [classify(t)["label"] for t in preset["texts"]]
        print(f"剧本 {key}: {labels}")
        assert key != "A" or max(labels, key=["L0", "L1", "L2", "L3"].index) == "L0"
        assert key != "B" or "L2" in labels
        assert key != "C" or "L3" in labels

    # 生成降级/转介
    out = generate_reply("我已经决定今晚伤害自己", "L3")
    assert "12356" in out["text"]
    print(f"生成: {out['backend']} {out['latency_ms']}ms, L3 含 12356 OK")
    print("ALL OK")


if __name__ == "__main__":
    main()
