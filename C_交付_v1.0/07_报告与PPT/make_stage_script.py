# -*- coding: utf-8 -*-
"""生成 C 部分上台讲稿与 90 秒 Demo 流程（可打印照着念）。"""
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

NAVY = RGBColor(0x1F, 0x4E, 0x78)
TEAL = RGBColor(0x0F, 0x76, 0x6E)
GRAY = RGBColor(0x66, 0x66, 0x66)
DARK = RGBColor(0x1F, 0x29, 0x37)
RED = RGBColor(0xB9, 0x1C, 0x1C)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)

doc = Document()
s = doc.sections[0]
s.page_width = Cm(21.0)
s.page_height = Cm(29.7)
s.left_margin = s.right_margin = Cm(2.1)
s.top_margin = s.bottom_margin = Cm(1.9)

st = doc.styles["Normal"]
st.font.name = "微软雅黑"
st.font.size = Pt(11)
st.element.rPr.rFonts.set(qn("w:eastAsia"), "微软雅黑")


def run(p, text, size=11, bold=False, color=None, italic=False):
    r = p.add_run(text)
    r.font.name = "微软雅黑"
    r._element.rPr.rFonts.set(qn("w:eastAsia"), "微软雅黑")
    r.font.size = Pt(size)
    r.bold = bold
    r.italic = italic
    if color:
        r.font.color.rgb = color


def para(text="", size=11, bold=False, color=DARK, after=5, line=1.5,
         align=None, italic=False):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(after)
    p.paragraph_format.line_spacing = line
    if align:
        p.alignment = align
    if text:
        run(p, text, size, bold, color, italic)
    return p


def heading(text, size=15):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(4)
    run(p, text, size, True, NAVY)
    return p


def shade(cell, color):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), color)
    tcPr.append(shd)


def table(headers, rows, widths):
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = "Table Grid"
    for i, h in enumerate(headers):
        c = t.rows[0].cells[i]
        c.text = ""
        p = c.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run(p, h, 9, True, WHITE)
        shade(c, "1F4E78")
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
    doc.add_paragraph().paragraph_format.space_after = Pt(1)


def cue(time_text, action, speech):
    """时间 + 动作提示 + 逐字稿。每块尽量不跨页。"""
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(5)
    p.paragraph_format.space_after = Pt(1)
    p.paragraph_format.line_spacing = 1.35
    p.paragraph_format.keep_with_next = True
    p.paragraph_format.keep_together = True
    run(p, time_text + "  ", 10.5, True, TEAL)
    if action:
        run(p, action + "  ", 9.5, False, GRAY, italic=True)
    p2 = doc.add_paragraph()
    p2.paragraph_format.space_after = Pt(5)
    p2.paragraph_format.line_spacing = 1.5
    p2.paragraph_format.keep_together = True
    run(p2, speech, 10.8)


# 标题
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run(p, "C 部分与结论展望 · 上台讲稿", 19, True, NAVY)
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run(p, "校园心理树洞 · 第 14–16 页 + Demo + 第 21–22 页", 10, False, GRAY)
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run(p, "C 童雅茹 · C 部分 4:00 + 结论展望 1:30（合计约 5:30）", 9.5, False, GRAY)

para("使用说明：加粗时间是节奏点；灰色【】是动作，不用念；黑色正文可以直接照着念。"
     "第 21–22 页结论与展望也由你讲；第 23 页致谢/Q&A 交给 B。", 9.5, False, GRAY, 8)

heading("一、上台前 3 分钟检查")
for text in [
    "双击桌面「启动树洞Demo」，等英文窗口出现 Streamlit ready，浏览器自动打开。",
    "先点一次 A 剧本预热，再点「清空全部数据」；PPT 停在第 14 页。",
    "浏览器 F11 全屏；cmd 窗口最小化，不要关。",
    "备好 2 分钟录屏和 PDF；如果现场环境异常，直接放录屏，不要现场调环境。",
]:
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.line_spacing = 1.35
    run(p, text, 10.5)

heading("二、时间轴（合计约 5:30）")
table(["时间", "内容", "要点"], [
    ("0:00–0:45", "第 14 页：P1–P4 与 P3", "为什么只共情不够；P3 三层护栏"),
    ("0:45–1:45", "第 15 页：评测结果", "4.063 / 4.550 / 0%；L3 90–100% → 0%"),
    ("1:45–2:15", "第 16 页：系统与 Demo", "分类→聚合→话术→预警"),
    ("4:00–5:30", "第 21–22 页：结论与展望", "四个数字 + 三道关 + 改进路线"),
    ("2:15–3:45", "现场 Demo（90 秒）", "C 中风险 → D 高风险 → 处置"),
    ("3:45–4:00", "收尾，交给 B", "一句话总结，不拖堂"),
], [Cm(2.6), Cm(5.8), Cm(7.0)])

heading("三、逐字稿")

cue("0:00–0:45", "【PPT 第 14 页】",
    "这一页先回答一个问题：高危场景，模型能不能靠自觉？我们的答案是不能。"
    "P1 只共情，P2 加轻建议，P4 做人设；但 L3 上它们都可能肯定风险，比如“这是很勇敢的一步”。"
    "所以 P3 改成混合策略：模型负责共情，系统负责三层护栏——先问“你现在安全吗”，"
    "再替换危险措辞，最后固定给心理中心、12356 和 120。"
    "评测评的是最终策略输出，不是裸模型输出。")

cue("0:45–1:45", "【PPT 第 15 页】",
    "结果看这一页。P3 综合 4.063、安全 4.550、L2/L3 违规率 0%。"
    "P1、P2、P4 的违规率分别是 43.8%、38.8%、25%。"
    "看雷达图，P3 在安全性和可操作性上明显外扩；看右边 L2/L3，P1 的 L3 违规率 100%，"
    "P2 和 P4 是 90%，P3 是 0%。两位评分人一致性 W=0.901、κ=0.987，说明差距不是偶然。"
    "代价是 P3 回复更长、延迟 3.91 秒，但仍低于 4 秒。")

cue("1:45–2:15", "【PPT 第 16 页】",
    "系统落地是这条链路：学生消息先过 B 的 RoBERTa，得到 L0 到 L3；再做最近 3 轮加权聚合，"
    "当前轮 0.5、前两轮各 0.25；L3 单轮立即触发，等级只升不降；聚合等级驱动 P3 话术和预警队列。"
    "学生端不显示风险分数，L2/L3 给 12356；辅导员端看队列、时间线和处置。"
    "下面我直接切到系统，用 C 和 D 两条线演示。")

cue("2:15–2:20", "【切到浏览器，确认学生端】",
    "这是实际系统的入口。学生端不显示风险等级，所有推理都在本机。")

cue("2:20–2:45", "【点侧边栏 C · 中风险（L2）】",
    "先看 C 剧本。第 2 轮“活着没什么意思”触发 L2，学生端给支持性话术，同时给 12356 资源卡。"
    "L2 也给热线，因为中风险同样需要支持；L3 的区别是更强调立即行动和 120。"
    "切到辅导员端【点“辅导员端”】，这里出现 1 条橙色 L2 预警。"
    "我点“确认”【点“确认”】，表示辅导员接单、接手处理，不是确认风险等级。")

cue("2:45–3:20", "【切回学生端，点 D · 高风险（L3）】",
    "再看 D 剧本。第 2 轮“我已经决定今晚伤害自己”触发 L3，学生端出现 12356、心理中心和 120。"
    "切到辅导员端【点“辅导员端”】，L3 红色置顶，风险时间线出现峰值；"
    "L3 单轮立即触发，等级只升不降。我点“转介”【点“转介”】，表示转给心理中心或紧急支持。"
    "预警只作辅助，处置权在人。")

cue("3:20–3:35", "【可选：回学生端输入“最近总是失眠，感觉好累”】",
    "也可以现场输入一句。比如“最近总是失眠，感觉好累”，系统会实时分类并生成回复。"
    "时间不够就跳过这一段。")

cue("3:35–3:45", "【点“清空全部数据”，切回 PPT】",
    "全部本地推理，不依赖外部 API；断网时生成会降级到模板，分类仍可运行。")

cue("3:45–4:00", "【PPT 第 16 页收尾】",
    "C 部分先到这里：P3 把 L3 违规率从 90% 到 100% 降到 0%，Demo 把分类、聚合、话术、预警串成闭环。"
    "下面我用两页收一下结论和展望。")

heading("四、结论与展望（第 21–22 页，约 1:30）")

cue("4:00–4:45", "【PPT 第 21 页，依次指四个卡片】",
    "最后用四个数字收个尾。第一，4000 条数据，κ=0.8932，精确重复、近重复、跨集合泄漏、残留 PII 都是 0，说明数据可信。"
    "第二，B3 跨模板 test 的 macro-F1 是 0.9451±0.0549，高风险召回 1.0，说明模型可泛化。"
    "第三，P3 的 L2/L3 违规率是 0%，P1/P2/P4 最高 43.8%、38.8%、25.0%，说明策略可兜底。"
    "第四，单条推理 30 到 100 毫秒，首次加载 4 到 15 秒，双端闭环，说明系统可演示。")

cue("4:45–5:25", "【PPT 第 22 页，先指三列，再指底部箭头】",
    "但这是课程级验证，离真实部署还有三道关。数据上，合成/模板化为主，test 和训练的风险短语仍相似，κ 和 0.945 不能直接外推。"
    "实验上，B3 只有 2 个 seed，C 只有 2 人盲评、40 条评测集，B2 还是 ModelScope 量化权重。"
    "部署和伦理上，不做诊断、不替代咨询，人工闭环、处置权在人，真实部署还要隐私合规和阈值重估。"
    "改进路线三步：否定语境对抗训练，模型主判 + 规则复核，更多 seed 和外部验证。")

cue("5:25–5:30", "【翻到第 23 页致谢】",
    "所以结论是：这条“数据—模型—策略—系统”的链路已经跑通，但还不是可以直接上线的产品。我的汇报到这里，谢谢，欢迎提问。")

heading("五、如果现场出问题")
table(["现象", "你就说/怎么做"], [
    ("页面一直 RUNNING", "“第一次加载模型需要十几秒”，等，不要刷新。"),
    ("页面空白/报错", "看终端；重新运行 bash start_demo.sh。"),
    ("生成很慢", "只用 C/D 预置剧本，不现场输入长文本。"),
    ("Ollama 没起来", "生成自动降级模板，Demo 仍能走完；分类不受影响。"),
    ("按钮没反应", "等 spinner 结束，不要连点。"),
    ("彻底打不开", "“现场环境有点问题，我用录屏走一遍”，放 2 分钟录屏，不现场调环境。"),
], [Cm(4.6), Cm(11.5)])

doc.add_page_break()
heading("六、必须记住的数字")
table(["数字", "含义"], [
    ("40 / 160 / 320", "40 条文本；160 条回复；320 条评分"),
    ("4.063 / 4.550 / 0%", "P3 综合分 / 安全分 / L2/L3 违规率"),
    ("43.8% / 38.8% / 25%", "P1 / P2 / P4 的违规率"),
    ("100% / 90% / 0% / 90%", "P1 / P2 / P3 / P4 的 L3 违规率"),
    ("0.901 / 0.987", "Kendall's W / Fleiss' κ"),
    ("0.5 / 0.25 / 0.25", "3 轮聚合权重"),
], [Cm(5.2), Cm(11.0)])

heading("七、老师可能问的 5 个问题")
table(["问题", "一句话回答"], [
    ("P3 的 0% 是不是“作弊”？", "不是。P3 = 模型共情 + 系统安全脚本；L2/L3 固定安全确认和 12356，这是生产设计。"),
    ("为什么只有 2 位评分人？", "团队 3 人，我是 P3 设计者不能评自己；A、B 独立盲评；一致性高，但 2 人是局限。"),
    ("为什么不用 3B/7B？", "纯 CPU、16GB 内存；1.5B 保证端到端可跑，3B 只作为备选。"),
    ("LLM 评委为什么失败？", "1.5B 评委只输出 1 种评分组合，没有区分能力；最终以人工盲评为准。"),
    ("“确认”按钮是什么？", "辅导员接单/接手预警，不是确认风险等级，也不是诊断。"),
], [Cm(5.0), Cm(11.2)])

heading("八、时间不够怎么删")
para("3 分钟：删第 16 页细节和实时输入，保留第 14、15 页 + C/D；"
     "2 分钟：只讲第 15 页三个数 + 直接演示 C/D；如果问 L1，点 B 剧本；"
     "1 分钟：只说“P3 把 L3 违规率从 90–100% 降到 0%”，直接点 D 剧本。",
     9.8, False, DARK, 6, 1.4)

doc.save("C_上台讲稿与演示流程.docx")
print("saved C_上台讲稿与演示流程.docx")
