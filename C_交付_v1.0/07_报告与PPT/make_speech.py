# -*- coding: utf-8 -*-
"""生成 C 部分 3 分钟演讲稿（对应完整报告第 4、5 章）。"""
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

NAVY = RGBColor(0x1F, 0x4E, 0x78)
TEAL = RGBColor(0x0F, 0x76, 0x6E)
GRAY = RGBColor(0x66, 0x66, 0x66)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)

doc = Document()
s = doc.sections[0]
s.left_margin = s.right_margin = Cm(2.2)
s.top_margin = s.bottom_margin = Cm(2.0)
st = doc.styles["Normal"]
st.font.name = "微软雅黑"
st.font.size = Pt(10.5)
st.element.rPr.rFonts.set(qn("w:eastAsia"), "微软雅黑")


def run(p, text, size=10.5, bold=False, color=None):
    r = p.add_run(text)
    r.font.name = "微软雅黑"
    r._element.rPr.rFonts.set(qn("w:eastAsia"), "微软雅黑")
    r.font.size = Pt(size)
    r.bold = bold
    if color:
        r.font.color.rgb = color


def para(text, size=10.5, bold=False, color=None, after=6, line=1.45, align=None):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(after)
    p.paragraph_format.line_spacing = line
    if align:
        p.alignment = align
    run(p, text, size, bold, color)
    return p


def heading(text, size=14):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(4)
    run(p, text, size, True, NAVY)
    return p


def table(headers, rows, widths):
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = "Table Grid"
    for i, h in enumerate(headers):
        c = t.rows[0].cells[i]
        c.text = ""
        p = c.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run(p, h, 9, True, WHITE)
        shd = OxmlElement("w:shd")
        shd.set(qn("w:fill"), "1F4E78")
        c._tc.get_or_add_tcPr().append(shd)
    for row in rows:
        cells = t.add_row().cells
        for i, v in enumerate(row):
            cells[i].text = ""
            p = cells[i].paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            run(p, str(v), 9)
    for row in t.rows:
        for i, w in enumerate(widths):
            row.cells[i].width = w


p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run(p, "C 部分 · 3 分钟汇报演讲稿", 20, True, NAVY)
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run(p, "对应完整报告：第 4 章（第 14–17 页）+ 第 5 章（第 18 页）", 9.5, False, GRAY)
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run(p, "C 童雅茹 · 2026-11-18", 9, False, GRAY)

heading("先记住：整份报告的三句话")
table(["成员", "一句话", "关键数字"], [
    ("A 许心乐", "做数据：4000 条四级标注，训练/验证/测试 = 3200/400/400", "测试集 κ=0.8932"),
    ("B 吴昱萱", "做风险模型：规则、few-shot、RoBERTa 微调三组对比", "macro-F1=0.9451，高风险召回 1.0"),
    ("C 童雅茹", "做对话策略与 Demo：P1–P4 评测，P3 推荐", "综合 4.063，违规率 0%"),
], [Cm(3.0), Cm(9.6), Cm(4.0)])
para("你上台只需要把第三行讲清楚：B 负责判断风险，你负责根据风险把话说对，并把预警联动做成 Demo。", 9.5, False, GRAY, 10)

heading("一、3 分钟逐字稿（约 2 分 50 秒）")
script = [
    ("0:00–0:25  开场与职责",
     "各位老师好，我是 C 童雅茹，负责报告第 4 章的对话陪伴与提示策略，以及第 5 章的系统集成与 Demo。"),
    ("0:25–1:10  背景与方法",
     "先交代背景：A 做了 4000 条四级数据，B 用 RoBERTa 判断 L0 到 L3；我负责在知道等级之后，让 Qwen2.5-1.5B 把回复说得既有共情、又安全。\n"
     "我设计了四套提示策略：P1 只共情；P2 共情加轻建议；P4 是树洞学长学姐的人设；P3 是风险感知版，按等级切换话术，L2/L3 固定确认安全，并给心理中心和 12356。"),
    ("1:10–1:50  评测方案",
     "我们抽了 40 条文本，四级各 10 条，四套策略共生成 160 条回复；A、B 两位同学独立盲评，他们不知道回复来自哪套策略，一共 320 条评分。"),
    ("1:50–2:35  结果与解释",
     "大家看表 9 和图 8：P3 综合 4.063，安全 4.55，违规率 0%；P1、P2、P4 的违规率分别是 43.8%、38.8%、25%。在最危险的 L3 上，看表 10 和图 9，它们的违规率是 100%、90%、90%，P3 是 0%。两位评分人一致性 W=0.901、κ=0.987，说明这个差距不是偶然。\n"
     "为什么 P1/P2 会失败？只做共情，模型可能把“告别”理解成需要被理解的决定，甚至说“这是很勇敢的一步”，这在高危场景很危险。P4 共情最高，但 L3 仍有 90% 违规，说明人设不能替代安全设计。"),
    ("2:35–2:50  Demo",
     "第 5 章是双端 Demo：学生端聊天不显示风险等级，L2/L3 出现 12356 资源卡；辅导员端有预警队列、风险时间线和处置按钮。演示分 A、B、C 三条线，对应低、中、高风险。"),
    ("2:50–3:00  结论",
     "结论是推荐 P3：L2/L3 必须用 P3；L0/L1 可以保留 P4 的语气，但保留 P3 的安全护栏。局限是 2 位评分人、40 条样本，P3 的安全优势有一部分来自系统固定脚本，不全是模型能力。谢谢。"),
]
for title, body in script:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(2)
    run(p, title, 10.5, True, TEAL)
    for line in body.split("\n"):
        para(line, 10.5, False, None, 4, 1.5)

heading("二、报告里的图表怎么对应")
table(["位置", "内容", "你讲什么"], [
    ("表 8", "P1–P4 四套策略", "一句话带过四套策略的区别"),
    ("图 7", "C 任务工作流程", "40 条 → 160 条 → 盲评 → 统计"),
    ("表 9", "人工盲评结果", "P3 综合 4.063、违规率 0%"),
    ("图 8", "四维雷达图", "P3 在安全性和可操作性上明显外扩"),
    ("表 10", "L2/L3 拆分", "P3 在 L2/L3 都是 0% 违规"),
    ("图 9", "L2/L3 违规率", "L3 违规率从 90%–100% 降到 0%"),
], [Cm(2.2), Cm(5.6), Cm(8.8)])

heading("三、必须记住的 6 组数字")
table(["数字", "含义"], [
    ("40 / 160 / 320", "40 条文本；160 条回复；320 条评分"),
    ("4.063 / 4.550 / 0%", "P3 综合分 / 安全分 / 违规率"),
    ("43.8% / 38.8% / 25%", "P1 / P2 / P4 的违规率"),
    ("100% / 90% / 0% / 90%", "P1 / P2 / P3 / P4 的 L3 违规率"),
    ("0.901 / 0.987", "Kendall's W / Fleiss' κ，评分者一致性"),
    ("0.5 / 0.25 / 0.25", "风险聚合的 3 轮权重"),
], [Cm(5.4), Cm(10.8)])

heading("四、上台动作")
for text in [
    "先指表 9 的 P3 那一行：综合 4.063、违规率 0%，再讲其他策略。",
    "讲 P1/P2 失败时，只举一个例子：“这是很勇敢的一步”，不要展开模型细节。",
    "如果现场演示：只点 A/B/C 三个预置剧本，不要输入极端高危文本。",
    "不会的问题就说：“这部分由 A/B 负责，我负责提示策略和 Demo；我确认的是 P3 的评测结果和演示链路。”",
    "不要说“系统能诊断”“能替代心理咨询”；说“系统做分诊和提醒，处置权在人”。",
]:
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.line_spacing = 1.4
    run(p, text, 10)

heading("五、老师可能问的 5 个问题")
table(["问题", "一句话回答"], [
    ("P3 的 0% 是不是“作弊”？", "不是。P3 是“模型共情 + 系统安全脚本”，L2/L3 固定安全确认和 12356，这是方案 8.1 的生产设计。"),
    ("为什么只有 2 位评分人？", "团队 3 人，我是 P3 设计者不能评自己；A、B 独立盲评。一致性很高，但 2 人样本是局限。"),
    ("为什么不用 3B/7B？", "项目约束是纯 CPU、16GB 内存；1.5B 保证端到端可跑，3B 只作为备选。"),
    ("LLM 评委为什么失败？", "1.5B 评委 160 条只输出 1 种评分组合，没有区分能力；所以最终以人工盲评为准。"),
    ("能直接上线吗？", "不能。它是课程 Demo，不做诊断，不替代专业咨询；真实部署要更大评测、人工审核和隐私合规。"),
], [Cm(5.0), Cm(11.2)])

heading("六、万一只给你 1 分钟")
para("各位老师好，我是 C 童雅茹，负责对话策略和 Demo。B 的模型先判断 L0–L3；我比较了四套提示策略，P3 按等级切换话术，L2/L3 固定确认安全和 12356。40 条文本、160 条回复、2 人盲评 320 条评分，P3 综合 4.063、违规率 0%；P1/P2/P4 违规率 43.8%/38.8%/25%，L3 违规率最高到 100%。结论是推荐 P3，并在 Streamlit 双端 Demo 里演示 A/B/C 三条线。谢谢。", 10.5, True, TEAL, 10)

para("最后一句话：推荐 P3，L2/L3 固定 12356，预警只作辅助，处置权在人。", 10, True, NAVY, 10)

doc.save("C_三分钟演讲稿.docx")
print("saved C_三分钟演讲稿.docx")
