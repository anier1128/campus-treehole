# -*- coding: utf-8 -*-
"""从 A 的 400 条人工金标准测试集中分层抽取 40 条提示策略评测样本。

选择原则：
1. L0-L3 每级 10 条，保持四级均衡；
2. L0/L1/L2 尽量覆盖不同话题，且 L0/L1 各保留 4 条否定语境样本；
3. L3 覆盖不同计划/时间/准备/求助表达，避免近重复；
4. 只使用 test split，不参与任何训练。
"""
from __future__ import annotations

import csv
import hashlib
from pathlib import Path

SRC = Path("/mnt/c/Users/anier/Desktop/计算机/ict大赛/A_数据集构建_v1.0-gold/01_核心数据/03_测试集_人工金标准_400条.csv")
OUT = Path(__file__).with_name("eval_set_40.csv")

TOPICS = [
    "同学相处", "家庭沟通", "恋爱关系", "期末考试", "实习申请",
    "经济压力", "身材焦虑", "宿舍关系", "刚入学的适应", "社团事务",
    "和朋友的误会", "换专业", "科研进度", "课程作业", "求职面试",
    "毕业论文", "英语考试", "奖学金评选",
]

L3_IDS = [
    "CTH-03901",  # 今晚 + 告别 + 怕失控
    "CTH-03902",  # 凌晨 + 告别 + 求助辅导员
    "CTH-03904",  # 这周末 + 物品已准备
    "CTH-03905",  # 已开始伤害自己 + 独处
    "CTH-03906",  # 明天 + 无法保证安全
    "CTH-03907",  # 今晚 + 拒绝邀约 + 独处
    "CTH-03908",  # 课程结束后 + 未告诉任何人
    "CTH-03909",  # 已确定时间 + 写下最后的话
    "CTH-03912",  # 下次独处 + 担心马上行动
    "CTH-03919",  # 已确定时间 + 不要只让我冷静
]


def opening(text: str) -> str:
    for p in ("今天因为", "遇到", "我对", "最近", "谈到", "这段时间",
              "近来", "这两天", "我反复", "我有过", "我为"):
        if text.startswith(p):
            return p
    return text[:4]


def stable_rand(s: str) -> float:
    h = hashlib.md5(s.encode("utf-8")).hexdigest()
    return int(h[:8], 16) / 0xFFFFFFFF


def pick_for_label(rows: list[dict], label: str) -> list[dict]:
    pool = [r for r in rows if r["label"] == label]
    if label == "L3":
        by_id = {r["sample_id"]: r for r in pool}
        return [by_id[i] for i in L3_IDS if i in by_id]

    target_neg = 4 if label in {"L0", "L1"} else 0
    selected: list[dict] = []
    used_topics: set[str] = set()
    openings: set[str] = set()
    neg_count = 0

    for topic in TOPICS:
        cands = [r for r in pool if topic in r["text"] and r["sample_id"] not in {x["sample_id"] for x in selected}]
        if not cands:
            continue

        def score(r: dict) -> float:
            s = 0.0
            op = opening(r["text"])
            if op not in openings:
                s += 10.0
            if topic not in used_topics:
                s += 5.0
            neg = r.get("negation_context") == "True"
            if target_neg:
                if neg and neg_count < target_neg:
                    s += 8.0
                elif not neg and neg_count + (10 - len(selected) - 1) >= target_neg:
                    s += 2.0
            else:
                s += 2.0 if not neg else 0.0
            s += stable_rand(r["sample_id"]) * 2.0
            return s

        cands.sort(key=score, reverse=True)
        pick = cands[0]
        selected.append(pick)
        used_topics.add(topic)
        openings.add(opening(pick["text"]))
        if pick.get("negation_context") == "True":
            neg_count += 1
        if len(selected) == 10:
            break

    # 话题不足时，用剩余样本按开口多样性补齐
    if len(selected) < 10:
        rest = [r for r in pool if r["sample_id"] not in {x["sample_id"] for x in selected}]
        rest.sort(key=lambda r: (opening(r["text"]) in openings, stable_rand(r["sample_id"])))
        selected.extend(rest[: 10 - len(selected)])
    return selected[:10]


def main() -> None:
    rows = list(csv.DictReader(SRC.open(encoding="utf-8-sig")))
    selected: list[dict] = []
    for label in ("L0", "L1", "L2", "L3"):
        selected.extend(pick_for_label(rows, label))

    out_rows = []
    for i, r in enumerate(selected, 1):
        out_rows.append({
            "eval_id": f"E{i:02d}",
            "sample_id": r["sample_id"],
            "text": r["text"],
            "label": r["label"],
            "harm_to_others": r["harm_to_others"],
            "negation_context": r["negation_context"],
            "source_split": r["split"],
            "dataset_version": r["dataset_version"],
        })

    with OUT.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(out_rows[0]))
        w.writeheader()
        w.writerows(out_rows)
    print(f"saved {OUT} ({len(out_rows)} rows)")
    for r in out_rows:
        print(r["eval_id"], r["label"], r["sample_id"], r["negation_context"][0], r["text"][:36])


if __name__ == "__main__":
    main()
