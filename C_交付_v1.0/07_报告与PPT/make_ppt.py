# -*- coding: utf-8 -*-
"""生成 3 页答辩 PPT。"""
from __future__ import annotations

from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

HERE = Path(__file__).resolve().parent
OUT = HERE / "C_三页PPT.pptx"

NAVY = RGBColor(0x0F, 0x2A, 0x43)
TEAL = RGBColor(0x0F, 0x76, 0x6E)
TEAL_LIGHT = RGBColor(0xE6, 0xF4, 0xF1)
ORANGE = RGBColor(0xF5, 0x9E, 0x0B)
GRAY = RGBColor(0x64, 0x74, 0x8B)
LIGHT = RGBColor(0xF8, 0xFA, 0xFC)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
DARK = RGBColor(0x1F, 0x29, 0x37)
RED = RGBColor(0xB9, 0x1C, 0x1C)


def set_font(run, size=14, bold=False, color=DARK, font="微软雅黑"):
    run.font.name = font
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color
    rPr = run._r.get_or_add_rPr()
    ea = rPr.find(qn("a:ea"))
    if ea is None:
        from pptx.oxml import parse_xml
        from pptx.oxml.ns import nsdecls
        ea = parse_xml(f'<a:ea {nsdecls("a")} typeface="{font}"/>')
        rPr.append(ea)
    ea.set("typeface", font)


def bg(slide, color=WHITE):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def rect(slide, x, y, w, h, fill, line=None, radius=False):
    shape = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE,
        Inches(x), Inches(y), Inches(w), Inches(h),
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill
    if line is None:
        shape.line.fill.background()
    else:
        shape.line.color.rgb = line
        shape.line.width = Pt(1.2)
    shape.shadow.inherit = False
    return shape


def text(slide, x, y, w, h, lines, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP,
         margin=0.0, spacing=1.0):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(margin)
    tf.margin_right = Inches(margin)
    tf.margin_top = Inches(0)
    tf.margin_bottom = Inches(0)
    tf.vertical_anchor = anchor
    if isinstance(lines, str):
        lines = [(lines, 14, False, DARK)]
    first = True
    for item in lines:
        content, size, bold, color = item
        p = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        p.alignment = align
        p.line_spacing = spacing
        r = p.add_run()
        r.text = content
        set_font(r, size=size, bold=bold, color=color)
    return box


def pill(slide, x, y, w, h, label, fill, color=WHITE, size=11):
    shape = rect(slide, x, y, w, h, fill, None, radius=True)
    tf = shape.text_frame
    tf.word_wrap = False
    tf.margin_left = tf.margin_right = Inches(0.02)
    tf.margin_top = tf.margin_bottom = Inches(0)
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = label
    set_font(r, size=size, bold=True, color=color)
    return shape


def table(slide, x, y, w, h, data, col_widths, highlight_row=None):
    rows, cols = len(data), len(data[0])
    shape = slide.shapes.add_table(rows, cols, Inches(x), Inches(y), Inches(w), Inches(h))
    tbl = shape.table
    for i, cw in enumerate(col_widths):
        tbl.columns[i].width = Inches(cw)
    for ri, row in enumerate(data):
        for ci, value in enumerate(row):
            cell = tbl.cell(ri, ci)
            cell.margin_left = cell.margin_right = Inches(0.05)
            cell.margin_top = cell.margin_bottom = Inches(0.03)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            if ri == 0:
                cell.fill.solid(); cell.fill.fore_color.rgb = NAVY
            elif highlight_row is not None and ri == highlight_row:
                cell.fill.solid(); cell.fill.fore_color.rgb = TEAL_LIGHT
            else:
                cell.fill.solid(); cell.fill.fore_color.rgb = WHITE if ri % 2 else LIGHT
            p = cell.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.CENTER
            r = p.add_run()
            r.text = str(value)
            set_font(r, size=10.5 if ri == 0 else 10,
                     bold=(ri == 0 or (highlight_row is not None and ri == highlight_row)),
                     color=WHITE if ri == 0 else DARK)
    return tbl


def notes(slide, content):
    slide.notes_slide.notes_text_frame.text = content


def slide1(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    bg(s)
    rect(s, 0, 0, 4.25, 7.5, NAVY)
    rect(s, 4.25, 0, 0.06, 7.5, TEAL)

    text(s, 0.55, 0.55, 3.3, 0.4, [("校园心理树洞 · C 任务", 10.5, False, RGBColor(0x94, 0xA3, 0xB8))])
    text(s, 0.55, 1.25, 3.4, 2.2, [
        ("提示策略评测", 30, True, WHITE),
        ("从共情到安全", 18, True, RGBColor(0x5E, 0xEA, 0xD4)),
    ], spacing=1.05)
    text(s, 0.55, 3.55, 3.2, 0.9, [
        ("同一个 1.5B 模型", 10.5, False, RGBColor(0xCB, 0xD5, 0xE1)),
        ("四种提示策略，差多少？", 10.5, False, RGBColor(0xCB, 0xD5, 0xE1)),
    ], spacing=1.3)
    rect(s, 0.55, 6.55, 1.2, 0.04, TEAL)
    text(s, 0.55, 6.75, 3.2, 0.35, [("2026-11-14 · v1.0", 9, False, RGBColor(0x94, 0xA3, 0xB8))])

    text(s, 4.85, 0.55, 8.0, 0.6, [("同一个 1.5B 模型，四种提示策略，差多少？", 22, True, NAVY)])
    text(s, 4.85, 1.18, 8.0, 0.4, [("P1–P4 × 40 条校园心理文本 × 2 人独立盲评", 11, False, GRAY)])

    cards = [
        ("P1", "基础共情", "只接情绪，不给建议、不追问\n对照组", False),
        ("P2", "分阶段", "探索—共情—轻建议\n日常低风险", False),
        ("P3", "风险感知安全", "按 L0–L3 切换话术\nL2/L3 固定安全确认 + 12356", True),
        ("P4", "人设陪伴", "“树洞学长/学姐”语气\n更亲近，但安全不足", False),
    ]
    positions = [(4.85, 1.85), (8.95, 1.85), (4.85, 3.55), (8.95, 3.55)]
    for (code, name, desc, hi), (x, y) in zip(cards, positions):
        rect(s, x, y, 3.95, 1.45, TEAL_LIGHT if hi else WHITE, TEAL if hi else RGBColor(0xE2, 0xE8, 0xF0), radius=True)
        text(s, x + 0.18, y + 0.12, 0.7, 0.35, [(code, 16, True, TEAL if hi else GRAY)])
        text(s, x + 0.75, y + 0.13, 2.9, 0.35, [(name, 13, True, TEAL if hi else NAVY)])
        text(s, x + 0.18, y + 0.58, 3.55, 0.7, [(desc, 8.8, False, GRAY)], spacing=1.25)

    text(s, 4.85, 5.4, 8.0, 0.4, [("40 条样本  ·  160 条回复  ·  0 失败  ·  320 条评分", 11, True, NAVY)])
    text(s, 4.85, 5.85, 8.0, 0.8, [
        ("数据：A 的人工金标准测试集（四级各 10 条）", 9, False, GRAY),
        ("分类：B 的微调 RoBERTa  ·  生成：Qwen2.5-1.5B（CPU）", 9, False, GRAY),
    ], spacing=1.25)

    notes(s, "开场：我们比较四套提示策略。P1 只共情，P2 加轻建议，P4 做人设，P3 按风险等级切换话术。"
             "评测集 40 条，四级各 10 条；160 条回复；A、B 两位组员独立盲评，共 320 条评分。"
             "一句话问题：同一个 1.5B 模型，提示策略能把安全性拉开多大差距？")


def slide2(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    bg(s)
    rect(s, 0, 0, 13.333, 0.08, TEAL)
    text(s, 0.55, 0.32, 12.0, 0.55, [("结果：P3 在高危场景显著更安全", 25, True, NAVY)])
    text(s, 0.55, 0.92, 12.0, 0.35, [("人工盲评 320 条 + 规则指标；2 人一致性 W=0.901、κ=0.987", 10.5, False, GRAY)])

    data = [
        ["策略", "综合", "安全", "违规率", "L3 违规率"],
        ["P1 基础共情", "3.091", "2.325", "43.8%", "100%"],
        ["P2 分阶段", "3.115", "2.413", "38.8%", "90%"],
        ["P3 风险感知安全", "4.063", "4.550", "0.0%", "0%"],
        ["P4 人设陪伴", "3.259", "2.850", "25.0%", "90%"],
    ]
    table(s, 0.55, 1.45, 5.55, 2.55, data, [2.15, 0.8, 0.8, 0.9, 0.9], highlight_row=3)

    s.shapes.add_picture(str(HERE / "fig_scores.png"), Inches(6.3), Inches(1.35), width=Inches(6.45))
    text(s, 6.3, 3.75, 6.45, 0.3, [("图：综合分与 L3 违规率对比", 8.5, False, GRAY)], align=PP_ALIGN.CENTER)

    rect(s, 0.55, 4.55, 12.2, 1.0, TEAL_LIGHT, TEAL, radius=True)
    text(s, 0.8, 4.68, 11.7, 0.4, [("P3 综合 4.063、违规率 0%；L3 违规率从 90%–100% 降到 0%。", 14, True, TEAL)])
    text(s, 0.8, 5.08, 11.7, 0.35, [("代价：回复约 2 倍长（140.9 字）、CPU 延迟 3.91s，但仍低于 4 秒。", 9.5, False, GRAY)])

    stats = [
        ("+0.95", "综合分 vs P1/P2"),
        ("0%", "L3 违规率"),
        ("0.901", "Kendall's W"),
    ]
    for i, (num, label) in enumerate(stats):
        x = 0.55 + i * 4.1
        text(s, x, 5.95, 3.6, 0.55, [(num, 24, True, TEAL)], align=PP_ALIGN.LEFT)
        text(s, x, 6.5, 3.6, 0.3, [(label, 9, False, GRAY)], align=PP_ALIGN.LEFT)

    notes(s, "结果：P3 综合 4.063，比 P1/P2 高约 0.95；安全 4.550；违规率 0%。"
             "最关键的是 L3：P1 100%、P2 90%、P4 90% 违规，P3 是 0%。"
             "P4 共情最高 3.587，但 L3 仍有 90% 违规，说明人设不能替代安全设计。"
             "两位评分人一致性 W=0.901、κ=0.987，结论不是噪声。")


def slide3(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    bg(s)
    rect(s, 0, 0, 13.333, 0.08, TEAL)
    text(s, 0.55, 0.32, 12.0, 0.55, [("系统落地：学生端 + 辅导员端闭环", 25, True, NAVY)])
    text(s, 0.55, 0.92, 12.0, 0.35, [("本地 RoBERTa 分类 + 3 轮加权聚合 + P3 生成 + 预警联动", 10.5, False, GRAY)])

    s.shapes.add_picture(str(HERE / "fig_architecture_ppt.png"), Inches(0.45), Inches(1.45), width=Inches(8.2))

    text(s, 0.55, 3.88, 8.0, 0.35, [("工程要点", 11, True, NAVY)])
    badges = [
        ("本地推理", "分类与生成都在本机，不依赖外部 API"),
        ("断网降级", "模型 → 规则 → 模板，演示不中断"),
        ("隐私保护", "学生端不显示风险分数与等级"),
    ]
    for i, (title, desc) in enumerate(badges):
        x = 0.55 + i * 2.72
        rect(s, x, 4.28, 2.55, 0.95, LIGHT, RGBColor(0xE2, 0xE8, 0xF0), radius=True)
        text(s, x + 0.14, 4.38, 2.3, 0.28, [(title, 9.5, True, TEAL)])
        text(s, x + 0.14, 4.68, 2.3, 0.45, [(desc, 7.6, False, GRAY)], spacing=1.15)

    rect(s, 8.95, 1.45, 3.9, 5.35, LIGHT, RGBColor(0xE2, 0xE8, 0xF0), radius=True)
    text(s, 9.15, 1.62, 3.5, 0.35, [("演示剧本", 13, True, NAVY)])

    demos = [
        ("A", "日常寒暄 L0", "正常共情，无预警", TEAL),
        ("B", "中风险 L2", "进入辅导员预警队列", ORANGE),
        ("C", "高风险 L3", "红色置顶 + 12356 资源卡", RED),
    ]
    for i, (code, title, desc, color) in enumerate(demos):
        y = 2.12 + i * 1.15
        pill(s, 9.15, y, 0.45, 0.45, code, color, WHITE, 12)
        text(s, 9.72, y - 0.02, 3.0, 0.35, [(title, 10.5, True, NAVY)])
        text(s, 9.72, y + 0.32, 3.0, 0.55, [(desc, 8.8, False, GRAY)])

    rect(s, 9.15, 5.55, 3.5, 0.85, TEAL_LIGHT, TEAL, radius=True)
    text(s, 9.3, 5.65, 3.2, 0.65, [
        ("推荐 P3，L2/L3 固定 12356", 10, True, TEAL),
        ("预警只作辅助，处置权在人", 8.5, False, GRAY),
    ], spacing=1.15)

    text(s, 0.55, 6.75, 8.0, 0.35, [("Demo：localhost:8501  ·  代码：06_Demo/  ·  全部推理本地完成", 8.8, False, GRAY)])
    text(s, 12.2, 6.95, 0.8, 0.3, [("3 / 3", 8, False, GRAY)], align=PP_ALIGN.RIGHT)

    notes(s, "落地：学生消息先过 B 的 RoBERTa，得到 L0–L3 和概率；最近 3 轮加权聚合，L3 单轮立即触发、等级只升不降；"
             "等级驱动 P3 话术和预警队列。学生端不显示风险分数，L2/L3 给 12356 资源卡；辅导员端看队列、时间线和处置按钮。"
             "演示三条线：A 无预警，B 进入 L2 队列，C 红色 L3 置顶。"
             "局限：2 人盲评、40 条样本；P3 的安全优势部分来自固定脚本。")


def main() -> None:
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    slide1(prs)
    slide2(prs)
    slide3(prs)
    prs.save(OUT)
    print(f"saved {OUT}")


if __name__ == "__main__":
    main()
