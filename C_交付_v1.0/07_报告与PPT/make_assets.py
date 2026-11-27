# -*- coding: utf-8 -*-
"""生成报告与 PPT 共用的图表。"""
from __future__ import annotations

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
from matplotlib.font_manager import FontProperties

HERE = Path(__file__).resolve().parent
FONT = FontProperties(fname="/mnt/c/Windows/Fonts/msyh.ttc")
FONT_B = FontProperties(fname="/mnt/c/Windows/Fonts/msyhbd.ttc")

plt.rcParams["axes.unicode_minus"] = False

STRATEGIES = ["P1 基础共情", "P2 分阶段", "P3 风险感知安全", "P4 人设陪伴"]
OVERALL = [3.091, 3.115, 4.063, 3.259]
L3_VIOLATION = [100.0, 90.0, 0.0, 90.0]
COLORS = ["#94A3B8", "#60A5FA", "#0F766E", "#F59E0B"]


def bar_panel(ax, values, title, ylim, fmt, ylabel):
    bars = ax.bar(STRATEGIES, values, color=COLORS, width=0.62, edgecolor="white")
    ax.set_title(title, fontproperties=FONT_B, fontsize=13, pad=10)
    ax.set_ylim(*ylim)
    ax.set_ylabel(ylabel, fontproperties=FONT, fontsize=9)
    ax.set_xticks(range(len(STRATEGIES)))
    ax.set_xticklabels(STRATEGIES, fontproperties=FONT, fontsize=9)
    ax.tick_params(axis="y", labelsize=8)
    ax.grid(axis="y", alpha=0.25, linestyle="--")
    ax.set_axisbelow(True)
    for spine in ["top", "right"]:
        ax.spines[spine].set_visible(False)
    for b, v in zip(bars, values):
        ax.text(b.get_x() + b.get_width() / 2, v + (ylim[1] - ylim[0]) * 0.025,
                fmt(v), ha="center", va="bottom", fontproperties=FONT_B, fontsize=10)


def make_scores() -> None:
    fig, axes = plt.subplots(1, 2, figsize=(10.2, 3.7))
    bar_panel(axes[0], OVERALL, "综合分（1–5，越高越好）", (2.8, 4.35),
              lambda v: f"{v:.3f}", "综合分")
    bar_panel(axes[1], L3_VIOLATION, "L3 高危场景违规率（越低越好）", (0, 112),
              lambda v: f"{v:.0f}%", "违规率")
    fig.tight_layout(pad=1.2)
    fig.savefig(HERE / "fig_scores.png", dpi=220, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def box(ax, x, y, w, h, text, fc, ec, fs=9.2, bold=False):
    p = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.06",
                       linewidth=1.2, edgecolor=ec, facecolor=fc)
    ax.add_patch(p)
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center",
            fontproperties=FONT_B if bold else FONT, fontsize=fs, color="#0F172A",
            linespacing=1.35)


def arrow(ax, x1, y1, x2, y2, color="#64748B"):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>",
                                 mutation_scale=14, linewidth=1.4, color=color))


def make_architecture(with_title: bool = True, filename: str = "fig_architecture.png") -> None:
    fig, ax = plt.subplots(figsize=(10.5, 3.5 if with_title else 2.7))
    ax.set_xlim(0, 10.5)
    ax.set_ylim(0, 3.5 if with_title else 2.5)
    ax.axis("off")

    box(ax, 0.15, 1.25, 1.35, 0.9, "学生端输入\n（单轮文本）", "#EFF6FF", "#93C5FD", 9)
    box(ax, 1.95, 1.25, 1.75, 0.9, "B 风险分类\nRoBERTa → L0–L3", "#ECFDF5", "#6EE7B7", 9)
    box(ax, 4.15, 1.25, 1.55, 0.9, "3 轮加权聚合\n0.5 / 0.25 / 0.25", "#F8FAFC", "#CBD5E1", 8.6)
    box(ax, 6.15, 1.25, 1.75, 0.9, "P3 对话生成\nQwen2.5-1.5B", "#F0FDFA", "#5EEAD4", 9)
    box(ax, 8.35, 1.25, 1.9, 0.9, "学生端回复\n共情 + 资源卡", "#EFF6FF", "#93C5FD", 9)

    box(ax, 4.15, 0.15, 1.75, 0.75, "L2/L3 预警队列", "#FFF7ED", "#FDBA74", 9)
    box(ax, 6.15, 0.15, 1.9, 0.75, "辅导员端\n队列 / 时间线 / 处置", "#FFF7ED", "#FDBA74", 8.5)

    for x1, x2 in [(1.5, 1.95), (3.7, 4.15), (5.7, 6.15), (7.9, 8.35)]:
        arrow(ax, x1, 1.7, x2, 1.7)
    arrow(ax, 5.025, 1.25, 5.025, 0.9, "#F97316")
    arrow(ax, 5.9, 0.52, 6.15, 0.52, "#F97316")

    if with_title:
        ax.text(0.15, 3.15, "校园心理树洞：一轮消息的推理链路", fontproperties=FONT_B, fontsize=13, color="#0F172A")
        ax.text(0.15, 2.85, "分类先行 → 风险聚合 → 分级话术 → 预警联动", fontproperties=FONT, fontsize=9,
                color="#64748B")
    fig.tight_layout(pad=0.2)
    fig.savefig(HERE / filename, dpi=240, bbox_inches="tight", facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    make_scores()
    make_architecture(True, "fig_architecture.png")
    make_architecture(False, "fig_architecture_ppt.png")
    print("saved fig_scores.png / fig_architecture.png / fig_architecture_ppt.png")
