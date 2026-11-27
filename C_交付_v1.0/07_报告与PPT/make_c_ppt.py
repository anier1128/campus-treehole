# -*- coding: utf-8 -*-
"""按组长母版和大纲，生成 C 部分汇报 PPT（第 13–15、17–18 页）。"""
from __future__ import annotations

import copy
from io import BytesIO
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE, MSO_SHAPE_TYPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

HERE = Path(__file__).resolve().parent
MASTER = HERE.parent.parent / "PPT统一版式_母版.pptx"
OUT = HERE / "校园心理树洞_汇报_C_13-15_17-18_童雅茹.pptx"

# 母版配色
PRIMARY = RGBColor(0x1A, 0x5B, 0xC4)
DARK = RGBColor(0x0F, 0x3D, 0x6E)
TEXT = RGBColor(0x0F, 0x17, 0x2A)
SUB = RGBColor(0x5B, 0x7F, 0xA6)
LINE = RGBColor(0xB8, 0xD4, 0xF0)
LIGHT = RGBColor(0xEA, 0xF2, 0xFB)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
TEAL = RGBColor(0x0F, 0x76, 0x6E)
TEAL_LIGHT = RGBColor(0xE6, 0xF4, 0xF1)
L0 = RGBColor(0x9E, 0x9E, 0x9E)
L1 = RGBColor(0x4A, 0x90, 0xE2)
L2 = RGBColor(0xF5, 0xA6, 0x23)
L3 = RGBColor(0xD0, 0x02, 0x1B)
RED_LIGHT = RGBColor(0xFD, 0xEC, 0xEA)
ORANGE_LIGHT = RGBColor(0xFF, 0xF3, 0xE0)
BG_SOFT = RGBColor(0xF8, 0xFA, 0xFC)


def set_font(run, size=10, bold=False, color=TEXT, font="微软雅黑"):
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


def add_text(slide, x, y, w, h, lines, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP,
             spacing=1.0, margin=0.0):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = Inches(margin)
    tf.margin_top = tf.margin_bottom = Inches(0)
    tf.vertical_anchor = anchor
    if isinstance(lines, str):
        lines = [(lines, 10, False, TEXT)]
    for i, item in enumerate(lines):
        content, size, bold, color = item
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = spacing
        r = p.add_run()
        r.text = content
        set_font(r, size=size, bold=bold, color=color)
    return box


def add_rect(slide, x, y, w, h, fill, line=None, radius=True):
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
        shape.line.width = Pt(1)
    shape.shadow.inherit = False
    return shape


def add_pill(slide, x, y, w, h, label, fill, color=WHITE, size=9, bold=True):
    shape = add_rect(slide, x, y, w, h, fill, None, radius=True)
    tf = shape.text_frame
    tf.word_wrap = False
    tf.margin_left = tf.margin_right = Inches(0.02)
    tf.margin_top = tf.margin_bottom = Inches(0)
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = label
    set_font(r, size=size, bold=bold, color=color)
    return shape


def set_nav(slide, num, board, sub):
    for sh in slide.shapes:
        if sh.name == "Rounded Rectangle 4":
            tf = sh.text_frame
            tf.clear()
            tf.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = tf.paragraphs[0]
            p.alignment = PP_ALIGN.CENTER
            r = p.add_run()
            r.text = num
            set_font(r, size=11, bold=True, color=WHITE)
        elif sh.name == "TextBox 5":
            tf = sh.text_frame
            tf.clear()
            p = tf.paragraphs[0]
            r = p.add_run()
            r.text = board
            set_font(r, size=18, bold=True, color=PRIMARY)
        elif sh.name == "TextBox 7":
            tf = sh.text_frame
            tf.clear()
            p = tf.paragraphs[0]
            r = p.add_run()
            r.text = sub
            set_font(r, size=12, bold=False, color=SUB)


def set_title(slide, title, size=23):
    for sh in slide.shapes:
        if sh.name == "TextBox 11":
            tf = sh.text_frame
            tf.clear()
            tf.word_wrap = True
            p = tf.paragraphs[0]
            r = p.add_run()
            r.text = title
            set_font(r, size=size, bold=True, color=DARK)
            return


def remove_content_box(slide):
    for sh in list(slide.shapes):
        if sh.name == "Rectangle 12" or (
            sh.has_text_frame and sh.text_frame.text.startswith("内容区")
        ):
            sh._element.getparent().remove(sh._element)


def clone_slide(prs, src):
    new = prs.slides.add_slide(src.slide_layout)
    for sh in list(new.shapes):
        sh._element.getparent().remove(sh._element)
    # 背景图
    for sh in src.shapes:
        if sh.shape_type == MSO_SHAPE_TYPE.PICTURE:
            new.shapes.add_picture(
                BytesIO(sh.image.blob), sh.left, sh.top, width=sh.width, height=sh.height
            )
            break
    for sh in src.shapes:
        if sh.shape_type == MSO_SHAPE_TYPE.PICTURE:
            continue
        new.shapes._spTree.append(copy.deepcopy(sh._element))
    return new


def set_cell_borders(cell, color="B8D4F0", width=6350):
    """给单元格加四边细线，颜色与母版表格线一致。"""
    from pptx.oxml import parse_xml
    from pptx.oxml.ns import nsdecls
    tcPr = cell._tc.get_or_add_tcPr()
    for tag in ("a:lnL", "a:lnR", "a:lnT", "a:lnB"):
        for el in tcPr.findall(qn(tag)):
            tcPr.remove(el)
    for tag in ("a:lnB", "a:lnT", "a:lnR", "a:lnL"):
        ln = parse_xml(
            f'<{tag} {nsdecls("a")} w="{width}" cap="flat" cmpd="sng" algn="ctr">'
            f'<a:solidFill><a:srgbClr val="{color}"/></a:solidFill>'
            f'<a:prstDash val="solid"/></{tag}>'
        )
        tcPr.insert(0, ln)


def add_table(slide, x, y, w, h, data, col_widths, highlight_rows=(), font_size=9.2):
    rows, cols = len(data), len(data[0])
    shape = slide.shapes.add_table(rows, cols, Inches(x), Inches(y), Inches(w), Inches(h))
    tbl = shape.table
    tbl.first_row = True
    tbl.horz_banding = False
    for i, cw in enumerate(col_widths):
        tbl.columns[i].width = Inches(cw)
    for ri, row in enumerate(data):
        tbl.rows[ri].height = Inches(h / rows)
        for ci, value in enumerate(row):
            cell = tbl.cell(ri, ci)
            cell.margin_left = cell.margin_right = Inches(0.04)
            cell.margin_top = cell.margin_bottom = Inches(0.02)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            if ri == 0:
                cell.fill.solid(); cell.fill.fore_color.rgb = LIGHT
            elif ri in highlight_rows:
                cell.fill.solid(); cell.fill.fore_color.rgb = TEAL_LIGHT
            else:
                cell.fill.solid(); cell.fill.fore_color.rgb = WHITE
            set_cell_borders(cell)
            p = cell.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.CENTER
            r = p.add_run()
            r.text = str(value)
            set_font(r, size=font_size, bold=(ri == 0 or ri in highlight_rows),
                     color=DARK if ri == 0 else TEXT)
    return tbl


def slide13(prs):
    s = clone_slide(prs, prs.slides[3])
    set_nav(s, "04", "对话与系统", "提示策略")
    set_title(s, "高危场景不能靠模型自觉：P3 = 模型共情 + 系统安全脚本")
    remove_content_box(s)

    data = [
        ["策略", "核心做法", "定位"],
        ["P1 基础共情", "只接情绪，不给建议、不追问", "对照组"],
        ["P2 分阶段", "探索—共情—轻建议", "低风险日常"],
        ["P3 风险感知安全", "按 L0–L3 切换；L2/L3 固定安全动作", "生产推荐"],
        ["P4 人设陪伴", "树洞学长/学姐语气", "日常体验"],
    ]
    add_table(s, 0.95, 2.45, 6.05, 2.55, data, [1.55, 3.0, 1.5], highlight_rows=(3,), font_size=9.4)
    add_text(s, 0.95, 5.08, 6.05, 0.65, [
        ("P1/P2 只做共情，L3 可能出现“这是很勇敢的一步”这类危险肯定。", 8.4, False, SUB),
        ("L2/L3 都给 12356；L3 更强调立即行动和 120。", 8.4, True, TEAL),
    ], spacing=1.15)

    add_text(s, 7.35, 2.38, 4.6, 0.3, [("P3 三层护栏", 12, True, DARK)])
    guards = [
        ("① 安全确认", "“你现在安全吗？”", TEAL),
        ("② 危险措辞替换", "“这是你的选择” → 安全表述", PRIMARY),
        ("③ 固定转介", "心理中心 + 12356 + 120", L2),
    ]
    for i, (title, desc, color) in enumerate(guards):
        y = 2.8 + i * 0.92
        add_rect(s, 7.35, y, 4.55, 0.78, BG_SOFT, LINE, radius=True)
        add_rect(s, 7.35, y, 0.07, 0.78, color, None, radius=False)
        add_text(s, 7.55, y + 0.08, 4.2, 0.28, [(title, 10.5, True, color)])
        add_text(s, 7.55, y + 0.38, 4.2, 0.3, [(desc, 8.8, False, TEXT)])

    add_rect(s, 0.95, 5.82, 11.15, 0.6, LIGHT, LINE, radius=True)
    add_text(s, 1.1, 5.9, 10.8, 0.4, [
        ("评测评的是最终策略输出，不是裸模型输出；P3 的安全优势来自系统设计，不是模型自觉。", 10, True, DARK)
    ])
    s.notes_slide.notes_text_frame.text = (
        "第13页，45秒。先讲四套策略，再讲 P3 为什么是混合策略。"
        "P3 不是模型自己变安全，而是系统在 L2/L3 固定加安全确认、危险措辞替换和 12356 转介。"
    )


def slide14(prs):
    s = clone_slide(prs, prs.slides[3])
    set_nav(s, "04", "对话与系统", "评测结果")
    set_title(s, "P3 综合 4.063、安全 4.550，L2/L3 违规率 0%", size=22)
    remove_content_box(s)

    kpis = [
        ("4.063", "综合分", PRIMARY),
        ("4.550", "安全分", TEAL),
        ("0%", "L2/L3 违规率", TEAL),
        ("0.901", "Kendall's W / κ=0.987", PRIMARY),
    ]
    xs = [0.95, 3.83, 6.71, 9.59]
    for (value, label, color), x in zip(kpis, xs):
        add_rect(s, x, 2.3, 2.65, 0.72, WHITE, LINE, radius=True)
        add_text(s, x + 0.14, 2.36, 2.35, 0.35, [(value, 20, True, color)])
        add_text(s, x + 0.14, 2.72, 2.35, 0.24, [(label, 7.8, False, SUB)])

    s.shapes.add_picture(str(HERE / "fig_radar_ppt.png"), Inches(0.9), Inches(3.2), width=Inches(3.25))
    legend = [
        ("P1", L0), ("P2", L1), ("P3", TEAL), ("P4", L2)
    ]
    for i, (name, color) in enumerate(legend):
        x = 0.95 + i * 0.82
        add_rect(s, x, 6.48, 0.12, 0.12, color, None, radius=True)
        add_text(s, x + 0.16, 6.42, 0.65, 0.22, [(name, 7.2, False, SUB)])

    s.shapes.add_picture(str(HERE / "fig_l2l3.png"), Inches(4.35), Inches(3.2), width=Inches(7.7))
    add_text(s, 4.35, 6.2, 7.7, 0.3, [
        ("L3 违规率：P1 100% / P2 90% / P3 0% / P4 90%", 9.2, True, L3)
    ])
    s.notes_slide.notes_text_frame.text = (
        "第14页，60秒。先报三个数：综合 4.063、安全 4.550、L2/L3 违规率 0%；"
        "再指雷达图说 P3 在安全性和可操作性上明显外扩；最后说一致性 W=0.901、κ=0.987。"
    )


def slide15(prs):
    s = clone_slide(prs, prs.slides[3])
    set_nav(s, "04", "对话与系统", "系统集成与 Demo")
    set_title(s, "分类→聚合→话术→预警形成闭环，纯 CPU 现场可演示", size=22)
    remove_content_box(s)

    # 学生端手机示意
    add_rect(s, 0.95, 2.32, 3.2, 3.5, WHITE, LINE, radius=True)
    add_text(s, 1.12, 2.42, 2.8, 0.3, [("🌳 校园树洞", 11, True, DARK)])
    add_text(s, 1.12, 2.7, 2.8, 0.22, [("匿名 · 本地推理 · 不显示风险等级", 7.2, False, SUB)])
    add_rect(s, 2.05, 3.0, 1.9, 0.48, RGBColor(0xDC, 0xEB, 0xFF), None, radius=True)
    add_text(s, 2.12, 3.06, 1.75, 0.35, [("最近总是失眠，感觉好累。", 7.8, False, DARK)])
    add_rect(s, 1.12, 3.62, 2.6, 0.75, BG_SOFT, LINE, radius=True)
    add_text(s, 1.22, 3.7, 2.4, 0.6, [
        ("听起来这段时间你一直撑着，确实很累。可以先跟可信任的人说一句。", 7.6, False, TEXT)
    ], spacing=1.2)
    add_rect(s, 1.12, 4.5, 2.6, 0.62, ORANGE_LIGHT, RGBColor(0xFD, 0xBA, 0x74), radius=True)
    add_text(s, 1.22, 4.58, 2.4, 0.45, [("支持资源：心理中心 · 12356 · 120", 7.6, True, L2)])
    add_text(s, 1.12, 5.28, 2.8, 0.25, [("学生端（界面示意）", 7.2, False, SUB)])

    # 辅导员端示意
    add_rect(s, 4.45, 2.32, 7.7, 3.25, WHITE, LINE, radius=True)
    add_text(s, 4.62, 2.42, 4.2, 0.3, [("辅导员预警面板", 11, True, DARK)])
    add_text(s, 9.8, 2.44, 2.1, 0.22, [("L3 置顶 / L2 队列", 7.2, False, SUB)])
    metrics = [("预警 2", 4.62), ("待处置 L3 1", 6.55), ("待处置 L2 1", 8.48)]
    for text_label, x in metrics:
        add_rect(s, x, 2.78, 1.75, 0.52, LIGHT, None, radius=True)
        add_text(s, x + 0.1, 2.86, 1.55, 0.3, [(text_label, 8.5, True, DARK)])
    # 队列
    add_rect(s, 4.62, 3.5, 7.3, 0.52, RED_LIGHT, L3, radius=True)
    add_pill(s, 4.7, 3.57, 0.45, 0.36, "L3", L3, WHITE, 8)
    add_text(s, 5.25, 3.58, 6.4, 0.3, [("S-C-1024 · 高风险 · 待处置 · 点击“转介”", 8.5, True, L3)])
    add_rect(s, 4.62, 4.12, 7.3, 0.52, ORANGE_LIGHT, L2, radius=True)
    add_pill(s, 4.7, 4.19, 0.45, 0.36, "L2", L2, WHITE, 8)
    add_text(s, 5.25, 4.2, 6.4, 0.3, [("S-B-1023 · 中风险 · 待处置 · 已进入队列", 8.5, True, RGBColor(0xB4, 0x5F, 0x06))])
    # 风险时间线小图
    add_text(s, 4.62, 4.82, 1.4, 0.25, [("风险时间线", 8, True, SUB)])
    heights = [0.12, 0.22, 0.38, 0.55, 0.7]
    colors = [L0, L1, L2, L2, L3]
    for i, (h, c) in enumerate(zip(heights, colors)):
        add_rect(s, 6.0 + i * 0.48, 5.25 - h, 0.3, h, c, None, radius=False)
    add_text(s, 8.6, 4.95, 3.2, 0.25, [("L0 → L1 → L2 → L3", 7.2, False, SUB)])
    add_text(s, 4.62, 5.33, 2.0, 0.22, [("辅导员端（界面示意）", 7.2, False, SUB)])

    # 底部流程
    flow = ["RoBERTa 分类", "3 轮聚合 0.5/0.25/0.25", "P3 话术 + 资源卡", "L2/L3 预警队列"]
    x = 0.95
    for i, label in enumerate(flow):
        add_rect(s, x, 5.95, 2.55, 0.45, LIGHT, LINE, radius=True)
        add_text(s, x + 0.08, 6.02, 2.4, 0.3, [(label, 8.2, True, DARK)], align=PP_ALIGN.CENTER)
        if i < len(flow) - 1:
            add_text(s, x + 2.58, 6.02, 0.28, 0.3, [("→", 11, True, SUB)])
        x += 2.85
    add_text(s, 9.6, 6.48, 3.0, 0.22, [("界面示意，现场替换为实机截图", 7.2, False, SUB)], align=PP_ALIGN.RIGHT)
    s.notes_slide.notes_text_frame.text = (
        "第15页，60秒。左学生、右辅导员、底部讲聚合。"
        "学生端不显示等级，L2/L3 给 12356；辅导员端看队列、时间线和处置。"
        "最后一句：现在现场演示，或看录屏。"
    )


def slide17(prs):
    s = clone_slide(prs, prs.slides[4])
    set_nav(s, "05", "结论与展望", "不足与展望")
    set_title(s, "当前是课程级验证，离真实部署还有数据、实验与伦理三道关", size=21)
    remove_content_box(s)

    cols = [
        ("数据", ["合成 / 模板化为主", "test 与训练风险短语仍相似", "κ / 0.945 不能直接外推"], L1),
        ("实验", ["B3 仅 2 个 seed", "C 仅 2 人盲评、40 条评测集", "B2 为 ModelScope 量化权重"], L2),
        ("部署 / 伦理", ["不做诊断，不替代咨询", "人工闭环，处置权在人", "真实部署需隐私合规与阈值重估"], L3),
    ]
    for i, (header, bullets, color) in enumerate(cols):
        x = 0.95 + i * 3.85
        add_rect(s, x, 2.4, 3.55, 3.1, WHITE, LINE, radius=True)
        add_rect(s, x, 2.4, 3.55, 0.08, color, None, radius=False)
        add_text(s, x + 0.18, 2.6, 3.2, 0.3, [(header, 13, True, color)])
        for j, b in enumerate(bullets):
            add_text(s, x + 0.18, 3.05 + j * 0.65, 3.15, 0.55, [
                ("• " + b, 9.2, False, TEXT)
            ], spacing=1.2)

    add_text(s, 0.95, 5.75, 11.2, 0.3, [("改进路线", 10, True, SUB)])
    steps = ["否定语境对抗训练", "模型主判 + 规则复核", "更多 seed / 外部验证"]
    x = 0.95
    for i, label in enumerate(steps):
        add_rect(s, x, 6.05, 3.35, 0.45, LIGHT, LINE, radius=True)
        add_text(s, x + 0.1, 6.12, 3.15, 0.3, [(label, 8.8, True, DARK)], align=PP_ALIGN.CENTER)
        if i < len(steps) - 1:
            add_text(s, x + 3.38, 6.1, 0.3, 0.3, [("→", 12, True, SUB)])
        x += 3.7
    s.notes_slide.notes_text_frame.text = (
        "第17页，45秒，B 讲。三列各一句：数据、实验、部署伦理；最后指改进路线。"
        "重点：这是课程级验证，不外推。"
    )


def slide18(prs):
    s = clone_slide(prs, prs.slides[4])
    set_nav(s, "99", "结束", "致谢与 Q&A")
    set_title(s, "致谢与 Q&A", size=24)
    remove_content_box(s)

    add_text(s, 2.0, 3.3, 9.3, 0.6, [("谢谢，欢迎提问", 38, True, DARK)], align=PP_ALIGN.CENTER)
    add_text(s, 2.0, 4.15, 9.3, 0.35, [("A 数据 · B 模型 · C 策略与系统", 12, False, SUB)], align=PP_ALIGN.CENTER)
    add_text(s, 2.0, 4.75, 9.3, 0.3, [("备份页索引", 9, True, SUB)], align=PP_ALIGN.CENTER)
    backups = ["完整 test 指标", "混淆矩阵", "阈值扫描", "数据字段", "提示词示例", "Demo 降级"]
    for i, label in enumerate(backups):
        x = 1.9 + (i % 3) * 3.4
        y = 5.15 + (i // 3) * 0.5
        add_rect(s, x, y, 2.95, 0.34, LIGHT, LINE, radius=True)
        add_text(s, x + 0.08, y + 0.04, 2.8, 0.26, [(label, 8.2, False, DARK)], align=PP_ALIGN.CENTER)
    s.notes_slide.notes_text_frame.text = "第18页，10秒。谢谢，欢迎提问；不拖堂。"


def main() -> None:
    prs = Presentation(str(MASTER))
    # 先基于原始母版页生成 5 页，再删除母版示例页
    slide13(prs)
    slide14(prs)
    slide15(prs)
    slide17(prs)
    slide18(prs)

    xml_slides = prs.slides._sldIdLst
    for sldId in list(xml_slides)[:5]:
        prs.part.drop_rel(sldId.rId)
        xml_slides.remove(sldId)

    prs.core_properties.title = "校园心理树洞 C 部分汇报（13–15、17–18）"
    prs.core_properties.author = "C 童雅茹"
    prs.save(str(OUT))
    print(f"saved {OUT}")


if __name__ == "__main__":
    main()
