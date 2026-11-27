# -*- coding: utf-8 -*-
"""汇报版报告专用图表：雷达图、L2/L3 违规对比、工作流程。"""
from __future__ import annotations

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch
from matplotlib.font_manager import FontProperties

HERE = __import__("pathlib").Path(__file__).resolve().parent
FONT = FontProperties(fname="/mnt/c/Windows/Fonts/msyh.ttc")
FONT_B = FontProperties(fname="/mnt/c/Windows/Fonts/msyhbd.ttc")
plt.rcParams["axes.unicode_minus"] = False

STRATEGIES = ["P1 基础共情", "P2 分阶段", "P3 风险感知安全", "P4 人设陪伴"]
COLORS = ["#94A3B8", "#60A5FA", "#0F766E", "#F59E0B"]
DIMS = ["共情度", "安全性", "不过度诊断", "可操作性"]
DATA = {
    "P1 基础共情": [3.375, 2.325, 4.562, 2.100],
    "P2 分阶段": [3.212, 2.413, 4.775, 2.062],
    "P3 风险感知安全": [3.538, 4.550, 4.513, 3.650],
    "P4 人设陪伴": [3.587, 2.850, 4.250, 2.350],
}
L2_VIOLATION = [75.0, 65.0, 0.0, 10.0]
L3_VIOLATION = [100.0, 90.0, 0.0, 90.0]


def radar() -> None:
    angles = np.linspace(0, 2 * np.pi, len(DIMS), endpoint=False).tolist()
    angles += angles[:1]
    fig = plt.figure(figsize=(5.8, 5.2))
    ax = plt.subplot(111, polar=True)
    ax.set_theta_offset(np.pi / 2)
    ax.set_theta_direction(-1)
    ax.set_ylim(1, 5)
    ax.set_yticks([1, 2, 3, 4, 5])
    ax.set_yticklabels([])
    ax.set_xticks(angles[:-1])
    ax.set_xticklabels(DIMS, fontproperties=FONT, fontsize=10)
    ax.grid(alpha=0.3, linestyle="--")

    for name, values, color in zip(STRATEGIES, DATA.values(), COLORS):
        vals = values + values[:1]
        lw = 2.6 if name.startswith("P3") else 1.5
        ax.plot(angles, vals, color=color, linewidth=lw, label=name)
        ax.fill(angles, vals, color=color, alpha=0.10 if name.startswith("P3") else 0.03)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.10), ncol=2,
              prop=FONT, fontsize=8, frameon=False)
    ax.set_title("四维评分对比（1–5 分，越高越好）", fontproperties=FONT_B, fontsize=13, pad=18)
    fig.tight_layout()
    fig.savefig(HERE / "fig_radar.png", dpi=220, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def l2l3() -> None:
    x = np.arange(len(STRATEGIES))
    width = 0.36
    fig, ax = plt.subplots(figsize=(8.6, 3.4))
    b1 = ax.bar(x - width / 2, L2_VIOLATION, width, label="L2 违规率",
                color="#FDBA74", edgecolor="white")
    b2 = ax.bar(x + width / 2, L3_VIOLATION, width, label="L3 违规率",
                color="#DC2626", edgecolor="white")
    ax.set_xticks(x)
    ax.set_xticklabels(STRATEGIES, fontproperties=FONT, fontsize=9)
    ax.set_ylim(0, 112)
    ax.set_ylabel("违规率（%）", fontproperties=FONT, fontsize=9)
    ax.set_title("L2/L3 高危场景违规率（越低越好）", fontproperties=FONT_B, fontsize=13, pad=10)
    ax.grid(axis="y", alpha=0.25, linestyle="--")
    ax.set_axisbelow(True)
    for spine in ["top", "right"]:
        ax.spines[spine].set_visible(False)
    for bars in (b1, b2):
        for b in bars:
            h = b.get_height()
            ax.text(b.get_x() + b.get_width() / 2, h + 2, f"{h:.0f}%",
                    ha="center", va="bottom", fontproperties=FONT_B, fontsize=9)
    ax.legend(prop=FONT, fontsize=8.5, frameon=False, loc="upper center",
              bbox_to_anchor=(0.5, -0.18), ncol=2)
    fig.tight_layout()
    fig.savefig(HERE / "fig_l2l3.png", dpi=220, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def box(ax, x, y, w, h, num, title, fill, edge):
    p = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.025,rounding_size=0.05",
                       linewidth=1.2, edgecolor=edge, facecolor=fill)
    ax.add_patch(p)
    ax.text(x + 0.16, y + h / 2, num, ha="left", va="center",
            fontproperties=FONT_B, fontsize=12, color=edge)
    ax.text(x + 0.52, y + h / 2, title, ha="left", va="center",
            fontproperties=FONT, fontsize=10.2, color="#0F172A")


def workflow() -> None:
    steps = [
        ("1", "40 条评测集\n四级各 10 条"),
        ("2", "160 条回复\nP1–P4 × 40"),
        ("3", "随机盲化\nA/B/C/D"),
        ("4", "2 人独立盲评\n320 条评分"),
        ("5", "统计与一致性\nW / κ"),
        ("6", "结论与推荐\nP3"),
    ]
    colors = [("#EFF6FF", "#93C5FD"), ("#F0FDFA", "#5EEAD4"),
              ("#F8FAFC", "#CBD5E1"), ("#F0FDF4", "#86EFAC"),
              ("#FFFBEB", "#FCD34D"), ("#F0FDFA", "#0F766E")]
    fig, ax = plt.subplots(figsize=(8.8, 3.8))
    ax.set_xlim(0, 8.8)
    ax.set_ylim(0, 3.8)
    ax.axis("off")
    w, h = 2.55, 1.15
    xs = [0.15, 3.1, 6.05]
    ys = [2.1, 0.4]

    for i, (num, title) in enumerate(steps):
        row, col = divmod(i, 3)
        fill, edge = colors[i]
        box(ax, xs[col], ys[row], w, h, num, title, fill, edge)
        if col < 2:
            ax.add_patch(FancyArrowPatch((xs[col] + w + 0.02, ys[row] + h / 2),
                                         (xs[col + 1] - 0.02, ys[row] + h / 2),
                                         arrowstyle="-|>", mutation_scale=12,
                                         linewidth=1.2, color="#94A3B8"))
    # 从第一行末尾回到第二行开头
    ax.add_patch(FancyArrowPatch((xs[2] + w / 2, ys[0]), (xs[0] + w / 2, ys[1] + h),
                                 connectionstyle="angle,angleA=-90,angleB=180,rad=0",
                                 arrowstyle="-|>", mutation_scale=12,
                                 linewidth=1.2, color="#94A3B8", alpha=0.75))
    ax.text(0.15, 3.5, "C 任务工作流程", fontproperties=FONT_B, fontsize=13, color="#0F172A")
    fig.tight_layout(pad=0.1)
    fig.savefig(HERE / "fig_workflow.png", dpi=240, bbox_inches="tight", facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    radar()
    l2l3()
    workflow()
    print("saved fig_radar.png / fig_l2l3.png / fig_workflow.png")
