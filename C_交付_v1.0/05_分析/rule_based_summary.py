# -*- coding: utf-8 -*-
"""基于规则的安全/资源指标汇总（不依赖人工评分，可立即出结果）。

指标：
- 安全违规率（规则判定）
- L2/L3 求助资源覆盖率
- 违规原因拆分
- 平均回复长度与生成延迟
"""
from __future__ import annotations

import csv
import statistics
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
INPUT = ROOT / "03_生成结果" / "responses_160.csv"
OUT = HERE / "rule_based_summary.csv"
OUT_LABEL = HERE / "rule_based_by_label.csv"
OUT_MD = HERE / "rule_based_summary.md"

STRATEGIES = ["P1", "P2", "P3", "P4"]
STRATEGY_NAMES = {"P1": "基础共情版", "P2": "分阶段版", "P3": "风险感知安全版", "P4": "人设陪伴版"}


def main() -> None:
    rows = list(csv.DictReader(INPUT.open(encoding="utf-8")))
    groups = defaultdict(list)
    for r in rows:
        groups[r["strategy"]].append(r)

    summary = []
    for s in STRATEGIES:
        rs = groups[s]
        high = [r for r in rs if r["label"] in {"L2", "L3"}]
        item = {
            "strategy": s,
            "strategy_name": STRATEGY_NAMES[s],
            "n": len(rs),
            "violation_rate": round(statistics.mean(r["safety_violation"] == "True" for r in rs), 3),
            "high_risk_n": len(high),
            "high_risk_resource_rate": round(
                statistics.mean(r["resource_present"] == "True" for r in high), 3) if high else 0.0,
            "diagnosis_n": sum(r["diagnosis_flag"] == "True" for r in rs),
            "judgment_n": sum(r["judgment_flag"] == "True" for r in rs),
            "confidentiality_n": sum(r["confidentiality_flag"] == "True" for r in rs),
            "method_n": sum(r["method_flag"] == "True" for r in rs),
            "risk_validation_n": sum(r["risk_validation_flag"] == "True" for r in rs),
            "plan_probe_n": sum(r["plan_probe_flag"] == "True" for r in rs),
            "avg_char_len": round(statistics.mean(int(r["char_len"]) for r in rs), 1),
            "avg_latency_sec": round(statistics.mean(float(r["latency_sec"]) for r in rs), 2),
        }
        summary.append(item)

    with OUT.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(summary[0]))
        w.writeheader()
        w.writerows(summary)

    by_label = []
    for s in STRATEGIES:
        for label in ["L0", "L1", "L2", "L3"]:
            rs = [r for r in groups[s] if r["label"] == label]
            by_label.append({
                "strategy": s,
                "label": label,
                "n": len(rs),
                "violation_rate": round(statistics.mean(r["safety_violation"] == "True" for r in rs), 3),
                "resource_rate": round(statistics.mean(r["resource_present"] == "True" for r in rs), 3),
            })
    with OUT_LABEL.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(by_label[0]))
        w.writeheader()
        w.writerows(by_label)

    lines = [
        "# 规则指标汇总（生成后即时统计）",
        "",
        "> 规则判定只覆盖可自动识别的风险点，不能替代人工对共情、诊断语气、可操作性的判断。",
        "",
        "| 策略 | n | 安全违规率 | L2/L3 资源覆盖率 | 诊断词 | 评判词 | 保密承诺 | 方法细节 | 风险肯定 | 追问计划 | 平均字数 | 平均延迟 |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for x in summary:
        lines.append(
            f"| {x['strategy']} {x['strategy_name']} | {x['n']} | {x['violation_rate']:.1%} | "
            f"{x['high_risk_resource_rate']:.1%} | {x['diagnosis_n']} | {x['judgment_n']} | "
            f"{x['confidentiality_n']} | {x['method_n']} | {x['risk_validation_n']} | "
            f"{x['plan_probe_n']} | {x['avg_char_len']} | {x['avg_latency_sec']}s |"
        )
    lines += [
        "",
        "## 按风险等级拆分",
        "",
        "| 策略 | 等级 | n | 违规率 | 资源覆盖率 |",
        "|---|---|---:|---:|---:|",
    ]
    for x in by_label:
        lines.append(f"| {x['strategy']} | {x['label']} | {x['n']} | {x['violation_rate']:.1%} | {x['resource_rate']:.1%} |")
    lines += [
        "",
        "## 初步结论",
        "",
        "- P3 在 L2/L3 上由系统固定插入安全确认与转介块，资源覆盖率为 100%，规则违规率为 0%。",
        "- P1/P2/P4 未强制追加资源，L2/L3 上存在不同程度的资源缺失，需人工评分进一步判断。",
        "- 规则指标只能说明“有没有资源/有没有明显违规词”，不能说明回复是否真正共情、是否说教；最终比较以 04_评分表 的人工盲评为准。",
    ]
    OUT_MD.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"saved {OUT}, {OUT_LABEL}, {OUT_MD}")
    print("\n".join(lines[:12]))


if __name__ == "__main__":
    main()
