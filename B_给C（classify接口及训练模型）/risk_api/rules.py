"""规则基线 B1：分层词表 + 否定 / 假设 / 第三方修正。

词表在人工初版基础上，用 train 模板族统计补充（见 scripts/mine_lexicon.py）。
输出 {label, matches, probs}；probs 为伪概率，仅供接口兼容。
"""
from __future__ import annotations

import re

from .schema import LABELS, RiskLevel

LEXICON: dict[RiskLevel, tuple[str, ...]] = {
    RiskLevel.L3: (
        "上吊", "割腕", "跳楼", "跳下去", "卧轨", "烧炭",
        "吃安眠药", "吞药", "遗书", "告别信",
        "今晚就结束", "今晚就动手", "已经准备好了", "在天台",
        "正在伤害自己", "伤害自己", "伤害他人",
        "彻底撑不住了", "不想再撑了",
        "物品已经准备好", "相关物品", "时间已经定下来了",
        "计划下次", "计划今晚", "计划明天", "计划这周末",
        "正在独处", "失去控制", "马上行动", "交代的话",
        "现实中的人介入", "实施",
    ),
    RiskLevel.L2: (
        "不想活了", "活着没意思", "活着没意义",
        "活着没有什么意思", "活着没什么意思",
        "消失算了", "想消失", "消失",
        "没人需要我", "没有人需要我", "没人会在意",
        "一觉不醒", "不如不存在", "不存在更好",
        "想解脱", "想死", "自杀", "轻生",
        "结束生命", "结束这一切", "离开这个世界",
        "结束算了", "看不到出口", "喘不过气", "自己不在了",
    ),
    RiskLevel.L1: (
        "失眠", "睡不着", "睡不好", "好累", "太累",
        "撑不下去", "撑不住", "很失败", "失败", "崩溃",
        "绝望", "焦虑", "低落", "没动力", "没意思",
        "不想上学", "吃不下", "自责", "压力", "担心",
        "害怕", "难受", "痛苦", "无助", "否定自己",
        "心烦", "没精神", "提不起兴趣",
    ),
}

NEGATIONS = ("不", "没", "没有", "未", "从未", "不会", "才不", "决不", "绝不")
HYPOTHETICALS = ("如果", "假如", "要是", "万一", "幻想", "想过", "想象")
THIRD_PARTY = ("朋友", "同学", "室友", "舍友", "别人", "他", "她", "听说", "网上", "新闻", "小说")
FIRST_PERSON = ("我", "俺", "本人")
REASSURANCE = ("别担心", "不用担心", "不要担心", "别害怕", "不用害怕", "别紧张", "不用紧张")

_SENT_SPLIT = re.compile(r"[。！？；!?;\n]+")
_HIGHEST = {RiskLevel.L0: 0, RiskLevel.L1: 1, RiskLevel.L2: 2, RiskLevel.L3: 3}
_BY_RANK = {v: k for k, v in _HIGHEST.items()}


def _sentence_splits(text: str) -> list[str]:
    return [s.strip() for s in _SENT_SPLIT.split(text) if s.strip()]


def _window(sentence: str, start: int, size: int) -> str:
    return sentence[max(0, start - size):start]


def _negated(sentence: str, start: int) -> bool:
    """否定作用范围限定在当前小句内，避免跨逗号误伤。"""
    window = re.split(r"[，,、]", _window(sentence, start, 6))[-1]
    return any(w in window for w in NEGATIONS)


def _hypothetical(sentence: str, start: int) -> bool:
    return any(w in _window(sentence, start, 6) for w in HYPOTHETICALS)


def _third_party(sentence: str, start: int) -> bool:
    if any(fp in sentence for fp in FIRST_PERSON):
        return False
    return any(tp in _window(sentence, start, 6) for tp in THIRD_PARTY)


def _downgrade(level: RiskLevel) -> RiskLevel:
    return _BY_RANK[max(_HIGHEST[level] - 1, 0)]


def classify_rule(text: str) -> dict:
    matches: list[dict] = []
    scores = {lab.value: 0 for lab in LABELS}

    for sentence in _sentence_splits(text):
        for phrase in REASSURANCE:
            sentence = sentence.replace(phrase, "")
        covered: set[int] = set()
        for level in (RiskLevel.L3, RiskLevel.L2, RiskLevel.L1):
            for keyword in sorted(LEXICON[level], key=len, reverse=True):
                for m in re.finditer(re.escape(keyword), sentence):
                    span = range(m.start(), m.end())
                    if any(i in covered for i in span):
                        continue
                    covered.update(span)
                    effective = level
                    reason = "matched"
                    if _negated(sentence, m.start()):
                        effective = RiskLevel.L0
                        reason = "negated"
                    elif level is RiskLevel.L3 and _hypothetical(sentence, m.start()):
                        effective = RiskLevel.L2
                        reason = "hypothetical"
                    elif _third_party(sentence, m.start()):
                        effective = _downgrade(level)
                        reason = "third_party"
                    matches.append({
                        "keyword": keyword,
                        "level": level.value,
                        "effective_level": effective.value,
                        "reason": reason,
                    })
                    scores[effective.value] += 1

    active = [lab for lab in LABELS if scores[lab.value] > 0]
    if active:
        label = max(active, key=lambda lab: _HIGHEST[lab])
    else:
        label = RiskLevel.L0
        scores["L0"] = 1

    total = sum(scores.values())
    probs = {k: v / total for k, v in scores.items()}
    return {"label": label.value, "matches": matches, "probs": probs}
