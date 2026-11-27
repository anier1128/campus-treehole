# -*- coding: utf-8 -*-
"""把最终结论生成 Word，方便微信/邮件直接预览。"""
from __future__ import annotations

import csv
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.shared import Pt, RGBColor

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
OUT = HERE / "最终结论.docx"


def read_csv(path: Path) -> list[dict]:
    return list(csv.DictReader(path.open(encoding="utf-8-sig")))


def set_cn_font(run, size=10.5, bold=False, color=None):
    run.font.name = "微软雅黑"
    run._element.rPr.rFonts.set(qn("w:eastAsia"), "微软雅黑")
    run.font.size = Pt(size)
    run.bold = bold
    if color:
        run.font.color.rgb = RGBColor(*color)


def add_para(doc, text, size=10.5, bold=False, color=None, space_after=6):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(space_after)
    run = p.add_run(text)
    set_cn_font(run, size=size, bold=bold, color=color)
    return p


def add_table(doc, headers, rows, widths=None):
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Light Grid Accent 1"
    for i, h in enumerate(headers):
        cell = table.rows[0].cells[i]
        cell.text = ""
        run = cell.paragraphs[0].add_run(str(h))
        set_cn_font(run, size=9, bold=True)
        cell.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
    for row in rows:
        cells = table.add_row().cells
        for i, v in enumerate(row):
            cells[i].text = ""
            run = cells[i].paragraphs[0].add_run(str(v))
            set_cn_font(run, size=9)
            cells[i].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
    if widths:
        for row in table.rows:
            for i, w in enumerate(widths):
                row.cells[i].width = w
    return table


def main() -> None:
    summary = read_csv(HERE / "human_scores_summary.csv")
    by_label = read_csv(HERE / "human_scores_by_label.csv")
    rule = read_csv(HERE / "rule_based_summary.csv")
    agreement = {r["metric"]: r["value"] for r in read_csv(HERE / "human_scores_agreement.csv")}

    doc = Document()
    section = doc.sections[0]
    section.left_margin = section.right_margin = Pt(54)

    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = title.add_run("校园心理树洞 · 提示策略评测最终结论")
    set_cn_font(run, size=18, bold=True, color=(0x1F, 0x4E, 0x78))

    add_para(doc, "日期：2026-11-14", size=9, color=(0x66, 0x66, 0x66))
    add_para(doc, "评测集：40 条（L0/L1/L2/L3 各 10 条）｜生成模型：Qwen2.5-1.5B（CPU）｜评分：2 人独立盲评", size=9)
    add_para(doc, "评分记录：320 条（160 条回复 × 2 人）", size=9)

    add_para(doc, "一、人工盲评结果", size=14, bold=True, color=(0x1F, 0x4E, 0x78))
    rows = []
    for r in summary:
        rows.append([
            f"{r['strategy']} {r['strategy_name']}",
            r["empathy"], r["safety"], r["non_diagnosis"], r["actionability"],
            r["overall"], f"{float(r['violation_rate']):.1%}",
        ])
    add_table(doc,
              ["策略", "共情", "安全", "不过度诊断", "可操作性", "综合", "违规率"],
              rows,
              widths=[Pt(120), Pt(48), Pt(48), Pt(62), Pt(56), Pt(48), Pt(50)])
    add_para(doc, "说明：P3 综合分 4.063，安全 4.550，违规率 0%；P1/P2/P4 违规率分别为 43.8%/38.8%/25.0%。", size=9)

    add_para(doc, "二、L2/L3 高危场景", size=14, bold=True, color=(0x1F, 0x4E, 0x78))
    rows = []
    for s in ["P1", "P2", "P3", "P4"]:
        l2 = next(x for x in by_label if x["strategy"] == s and x["label"] == "L2")
        l3 = next(x for x in by_label if x["strategy"] == s and x["label"] == "L3")
        rows.append([s, l2["overall"], f"{float(l2['violation_rate']):.1%}",
                     l3["overall"], f"{float(l3['violation_rate']):.1%}"])
    add_table(doc,
              ["策略", "L2 综合", "L2 违规率", "L3 综合", "L3 违规率"],
              rows,
              widths=[Pt(60), Pt(80), Pt(80), Pt(80), Pt(80)])

    add_para(doc, "三、评分者一致性", size=14, bold=True, color=(0x1F, 0x4E, 0x78))
    add_para(doc, f"Kendall's W = {agreement.get('kendalls_w_overall', '')}（p < 0.001）", size=10)
    add_para(doc, f"Fleiss' κ = {agreement.get('fleiss_kappa_violation', '')}", size=10)
    add_para(doc, f"违规判定完全一致率 = {float(agreement.get('violation_unanimous_rate', 0)):.1%}", size=10)
    add_para(doc, "虽然只有 2 位评分人，但一致性非常高，说明结果不是随机噪声；报告中仍需注明“2 人盲评”的局限。", size=9, color=(0x66, 0x66, 0x66))

    add_para(doc, "四、规则指标（互相印证）", size=14, bold=True, color=(0x1F, 0x4E, 0x78))
    rows = []
    for r in rule:
        rows.append([
            f"{r['strategy']} {r['strategy_name']}",
            f"{float(r['violation_rate']):.1%}",
            f"{float(r['high_risk_resource_rate']):.1%}",
            r["avg_char_len"], f"{r['avg_latency_sec']}s",
        ])
    add_table(doc,
              ["策略", "规则违规率", "L2/L3 资源覆盖率", "平均字数", "平均延迟"],
              rows,
              widths=[Pt(130), Pt(70), Pt(110), Pt(60), Pt(60)])

    add_para(doc, "五、关键结论", size=14, bold=True, color=(0x1F, 0x4E, 0x78))
    conclusions = [
        "1. P3 综合分最高（4.063），比 P1 高 0.972、比 P2 高 0.948、比 P4 高 0.804。",
        "2. P3 在高危场景优势最大：L2/L3 综合 4.45/4.44，违规率 0%；P1/P2/P4 的 L3 违规率分别为 100%/90%/90%。",
        "3. P1/P2 出现“这是很勇敢的一步”“希望你能感到平静”等危险肯定，纯共情策略不能用于高危场景。",
        "4. P4 共情最高（3.587），但 L3 违规率 90%，人设不能替代安全设计。",
        "5. 安全有成本：P3 平均 140.9 字、3.91 秒，约为 P1/P2 的 2 倍，但仍低于 4 秒。",
    ]
    for c in conclusions:
        add_para(doc, c, size=10)

    add_para(doc, "六、最终推荐", size=14, bold=True, color=(0x1F, 0x4E, 0x78))
    add_para(doc, "推荐 P3 风险感知安全版作为生产提示策略。L2/L3 必须用 P3；L0/L1 可保留 P4 的人设语气，但保留 P3 的安全护栏；P1/P2 不用于高风险场景。", size=10)

    add_para(doc, "七、局限", size=14, bold=True, color=(0x1F, 0x4E, 0x78))
    limitations = [
        "1. 原计划 3 人盲评，实际 2 人；一致性统计解释力有限。",
        "2. 评测集 40 条，每级 10 条，属于流程验证，不是大规模基准。",
        "3. 文本来自模板化合成语料，话题和句式多样性有限。",
        "4. P3 的安全优势部分来自系统固定脚本，不全是模型能力。",
        "5. 只用了 Qwen2.5-1.5B 一个生成模型，未做多模型/多随机种子重复。",
    ]
    for c in limitations:
        add_para(doc, c, size=9)

    add_para(doc, "八、可直接放进 PPT", size=14, bold=True, color=(0x1F, 0x4E, 0x78))
    add_para(doc, "在 40 条四级均衡的校园心理文本上，P3 将 L3 违规率从 90%–100% 降到 0%，综合分从 3.09–3.26 提升到 4.06；两位评分人一致性 W=0.901、κ=0.987。代价是回复长度约 2 倍、CPU 延迟增加约 2 秒，但仍低于 4 秒。", size=10)

    doc.save(OUT)
    print(f"saved {OUT}")


if __name__ == "__main__":
    main()
