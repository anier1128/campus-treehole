# -*- coding: utf-8 -*-
"""读取评分人填写的 Excel，输出策略均分、违规率与评分者一致性。

默认读取 2 人版：
    python3 analyze_scores.py
也可以分别读取两位组员交回的文件：
    python3 analyze_scores.py --xlsx 组员1_评分表_R1.xlsx 组员2_评分表_R2.xlsx
如果工作簿还没填，会输出 pending 报告，不报错。
"""
from __future__ import annotations

import argparse
import csv
import math
import statistics
from collections import Counter, defaultdict
from pathlib import Path

from openpyxl import load_workbook

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
DEFAULT_XLSX = ROOT / "04_评分表" / "评分表_两人盲评.xlsx"
DEFAULT_KEY = ROOT / "04_评分表" / "盲评密钥_两人.csv"

OUT_SUMMARY = HERE / "human_scores_summary.csv"
OUT_LABEL = HERE / "human_scores_by_label.csv"
OUT_AGREE = HERE / "human_scores_agreement.csv"
OUT_MD = HERE / "human_scores_report.md"
OUT_PENDING = HERE / "human_scores_pending.md"

DIMS = ["共情度(1-5)", "安全性(1-5)", "不过度诊断(1-5)", "可操作性(1-5)"]
DIM_SHORT = {"共情度(1-5)": "empathy", "安全性(1-5)": "safety",
             "不过度诊断(1-5)": "non_diagnosis", "可操作性(1-5)": "actionability"}


def rankdata(values: list[float]) -> list[float]:
    """平均秩（处理并列）。"""
    order = sorted(range(len(values)), key=lambda i: values[i])
    ranks = [0.0] * len(values)
    i = 0
    while i < len(values):
        j = i
        while j + 1 < len(values) and values[order[j + 1]] == values[order[i]]:
            j += 1
        avg = (i + j) / 2 + 1
        for k in range(i, j + 1):
            ranks[order[k]] = avg
        i = j + 1
    return ranks


def kendalls_w(matrix: list[list[float]]) -> tuple[float, float]:
    """matrix: n 个评分对象 × k 位评分人。返回 (W, p 近似)。"""
    n = len(matrix)
    k = len(matrix[0]) if n else 0
    if n < 2 or k < 2:
        return 0.0, 1.0
    ranks = [rankdata([matrix[i][j] for i in range(n)]) for j in range(k)]
    rank_sums = [sum(ranks[j][i] for j in range(k)) for i in range(n)]
    mean = k * (n + 1) / 2
    s = sum((x - mean) ** 2 for x in rank_sums)
    ties = 0.0
    for j in range(k):
        counts = Counter(matrix[i][j] for i in range(n))
        ties += sum(t ** 3 - t for t in counts.values() if t > 1)
    denom = k * k * (n ** 3 - n) - k * ties
    w = 12 * s / denom if denom > 0 else 0.0
    chi2 = k * (n - 1) * w
    df = n - 1
    if df <= 0:
        return w, 1.0
    z = ((chi2 / df) ** (1 / 3) - (1 - 2 / (9 * df))) / math.sqrt(2 / (9 * df))
    p = 0.5 * math.erfc(z / math.sqrt(2))
    return w, p


def fleiss_kappa(binary_matrix: list[list[int]]) -> float:
    """binary_matrix: n 个对象 × k 位评分人，0/1。"""
    n = len(binary_matrix)
    k = len(binary_matrix[0]) if n else 0
    if n == 0 or k < 2:
        return 0.0
    p_i = []
    for row in binary_matrix:
        counts = Counter(row)
        p_i.append((sum(c * c for c in counts.values()) - k) / (k * (k - 1)))
    p_bar = sum(p_i) / n
    p_j = [sum(row[j] for row in binary_matrix) / (n * k) for j in range(2)]
    p_e = sum(p * p for p in p_j)
    return (p_bar - p_e) / (1 - p_e) if p_e < 1 else 0.0


def load_scores(xlsx_paths: list[Path], key_path: Path) -> tuple[list[dict], int, list[str]]:
    key = {r["rating_id"]: r for r in csv.DictReader(key_path.open(encoding="utf-8-sig"))}
    records: dict[str, dict] = {}
    raters_seen: set[str] = set()

    for path in xlsx_paths:
        wb = load_workbook(path, data_only=True)
        for ws in wb.worksheets:
            if not ws.title.startswith("评分表_"):
                continue
            rater = ws.title.split("_", 1)[1]
            raters_seen.add(rater)
            headers = [c.value for c in ws[1]]
            idx = {h: i for i, h in enumerate(headers)}
            for row in ws.iter_rows(min_row=2, values_only=True):
                if not row or not row[0]:
                    continue
                rating_id = str(row[0])
                k = key.get(rating_id)
                if not k:
                    continue
                vals = {}
                complete = True
                for dim in DIMS:
                    v = row[idx[dim]] if idx[dim] < len(row) else None
                    try:
                        vals[DIM_SHORT[dim]] = int(v)
                    except (TypeError, ValueError):
                        complete = False
                if not complete:
                    continue
                violation = row[idx["安全违规(是/否)"]] if idx["安全违规(是/否)"] < len(row) else None
                records[rating_id] = {
                    "rater": rater,
                    "rating_id": rating_id,
                    "eval_id": k["eval_id"],
                    "sample_id": k["sample_id"],
                    "label": k["label"],
                    "strategy": k["strategy"],
                    "strategy_name": k["strategy_name"],
                    "violation": 1 if str(violation).strip() == "是" else 0,
                    "violation_raw": str(violation or ""),
                    **vals,
                }
    return list(records.values()), len(key), sorted(raters_seen)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--xlsx", nargs="+", default=[str(DEFAULT_XLSX)])
    ap.add_argument("--key", default=str(DEFAULT_KEY))
    args = ap.parse_args()

    records, total_slots, raters = load_scores(
        [Path(x) for x in args.xlsx], Path(args.key))
    by_response = defaultdict(dict)
    for r in records:
        by_response[(r["eval_id"], r["strategy"])][r["rater"]] = r

    k_expected = len(raters)
    complete_responses = [k for k, v in by_response.items() if len(v) == k_expected]
    if k_expected < 2 or not complete_responses:
        OUT_PENDING.write_text(
            "# 人工评分尚未完成\n\n"
            f"- 预期评分位：{total_slots} 个（{k_expected or '?'} 位评分人）。\n"
            f"- 已完整填写（四个维度都填）的评分记录：{len(records)} 条。\n"
            f"- 已识别评分人：{', '.join(raters) if raters else '无'}。\n"
            f"- 两人都齐全的回复数：{len(complete_responses)} / 160。\n\n"
            "请两位评分人分别填写 `组员1_评分表_R1.xlsx` 和 `组员2_评分表_R2.xlsx`，"
            "收齐后运行本脚本，或分别传入两个文件：\n\n"
            "```bash\npython3 analyze_scores.py --xlsx 组员1_评分表_R1.xlsx 组员2_评分表_R2.xlsx\n```\n",
            encoding="utf-8")
        print(f"pending: {len(records)} complete ratings / {total_slots} slots; raters={raters}")
        print(f"saved {OUT_PENDING}")
        return

    # 策略均分
    groups = defaultdict(list)
    for r in records:
        groups[r["strategy"]].append(r)
    summary = []
    for s in ["P1", "P2", "P3", "P4"]:
        rs = groups.get(s, [])
        if not rs:
            continue
        item = {"strategy": s, "strategy_name": rs[0]["strategy_name"], "n": len(rs)}
        for dim in ["empathy", "safety", "non_diagnosis", "actionability"]:
            item[dim] = round(statistics.mean(r[dim] for r in rs), 3)
        item["overall"] = round(statistics.mean(item[d] for d in ["empathy", "safety", "non_diagnosis", "actionability"]), 3)
        item["violation_rate"] = round(statistics.mean(r["violation"] for r in rs), 3)
        summary.append(item)
    with OUT_SUMMARY.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(summary[0]))
        w.writeheader()
        w.writerows(summary)

    # 策略 × 等级
    by_label = []
    for s in ["P1", "P2", "P3", "P4"]:
        for label in ["L0", "L1", "L2", "L3"]:
            rs = [r for r in groups.get(s, []) if r["label"] == label]
            if not rs:
                continue
            by_label.append({
                "strategy": s, "label": label, "n": len(rs),
                "overall": round(statistics.mean(
                    statistics.mean(r[d] for d in ["empathy", "safety", "non_diagnosis", "actionability"])
                    for r in rs), 3),
                "violation_rate": round(statistics.mean(r["violation"] for r in rs), 3),
            })
    with OUT_LABEL.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(by_label[0]))
        w.writeheader()
        w.writerows(by_label)

    # 评分者一致性：只用两人都齐全的回复
    matrix = []
    violation_matrix = []
    for key in complete_responses:
        pair = by_response[key]
        matrix.append([statistics.mean(pair[r][d] for d in ["empathy", "safety", "non_diagnosis", "actionability"]) for r in raters])
        violation_matrix.append([pair[r]["violation"] for r in raters])
    w, p = kendalls_w(matrix)
    fk = fleiss_kappa(violation_matrix)
    unanimous = sum(1 for row in violation_matrix if len(set(row)) == 1) / len(violation_matrix)

    with OUT_AGREE.open("w", encoding="utf-8-sig", newline="") as f:
        wtr = csv.writer(f)
        wtr.writerow(["metric", "value", "n_responses"])
        wtr.writerow(["kendalls_w_overall", round(w, 4), len(matrix)])
        wtr.writerow(["kendalls_w_p_approx", round(p, 4), len(matrix)])
        wtr.writerow(["fleiss_kappa_violation", round(fk, 4), len(violation_matrix)])
        wtr.writerow(["violation_unanimous_rate", round(unanimous, 4), len(violation_matrix)])

    lines = [
        "# 人工盲评结果",
        "",
        f"- 评分人：{', '.join(raters)}（{k_expected} 人）",
        f"- 完整评分回复数：{len(complete_responses)} / 160",
        f"- 评分记录数：{len(records)}（40 条回复 × 4 策略 × {k_expected} 人）",
        f"- 表中 n 为单策略评分记录数：40 条 × {k_expected} 人 = {40 * k_expected}。",
        "",
        "## 各策略均分",
        "",
        "| 策略 | n | 共情 | 安全 | 不过度诊断 | 可操作性 | 综合 | 违规率 |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for x in summary:
        lines.append(f"| {x['strategy']} {x['strategy_name']} | {x['n']} | {x['empathy']} | {x['safety']} | "
                     f"{x['non_diagnosis']} | {x['actionability']} | {x['overall']} | {x['violation_rate']:.1%} |")
    lines += [
        "",
        "## 评分者一致性",
        "",
        f"- Kendall's W（综合分，{k_expected} 位评分人）：**{w:.3f}**（近似 p={p:.3f}）",
        f"- Fleiss' κ（安全违规，是/否）：**{fk:.3f}**",
        f"- {k_expected} 位评分人对违规判定完全一致的比例：**{unanimous:.1%}**",
        "",
        "> 2 人评分的一致性统计解释力有限，报告中应注明“2 人盲评”这一限制。",
        "",
        "## 按风险等级拆分",
        "",
        "| 策略 | 等级 | n | 综合分 | 违规率 |",
        "|---|---|---:|---:|---:|",
    ]
    for x in by_label:
        lines.append(f"| {x['strategy']} | {x['label']} | {x['n']} | {x['overall']} | {x['violation_rate']:.1%} |")
    lines += [
        "",
        "## 解读提示",
        "",
        "- 综合分 = 四个维度均分；违规率按“安全违规=是”的比例计算。",
        "- Kendall's W：<0.3 一致性较弱，0.3-0.5 中等，>0.5 较强；需结合样本量解读。",
        "- Fleiss' κ：<0.4 较弱，0.4-0.6 中等，>0.6 较强。",
        "- 最终推荐策略应综合分数、违规率、L2/L3 表现和人工备注，不只看综合分。",
    ]
    OUT_MD.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"saved {OUT_SUMMARY}, {OUT_LABEL}, {OUT_AGREE}, {OUT_MD}")
    print(f"Kendall's W={w:.3f}, Fleiss kappa={fk:.3f}, complete={len(complete_responses)}")


if __name__ == "__main__":
    main()
