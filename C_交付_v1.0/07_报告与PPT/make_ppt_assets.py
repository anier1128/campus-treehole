# -*- coding: utf-8 -*-
"""生成 PPT 专用雷达图（无标题/图例，图例在 PPT 里手工排）。"""
from __future__ import annotations

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from pathlib import Path

from make_assets_v2 import COLORS, DATA, DIMS, FONT, STRATEGIES

HERE = Path(__file__).resolve().parent


def main() -> None:
    angles = np.linspace(0, 2 * np.pi, len(DIMS), endpoint=False).tolist()
    angles += angles[:1]
    fig = plt.figure(figsize=(4.6, 4.4))
    ax = plt.subplot(111, polar=True)
    ax.set_theta_offset(np.pi / 2)
    ax.set_theta_direction(-1)
    ax.set_ylim(1, 5)
    ax.set_yticks([1, 2, 3, 4, 5])
    ax.set_yticklabels([])
    ax.set_xticks(angles[:-1])
    ax.set_xticklabels(DIMS, fontproperties=FONT, fontsize=12)
    ax.grid(alpha=0.3, linestyle="--")
    for name, values, color in zip(STRATEGIES, DATA.values(), COLORS):
        vals = values + values[:1]
        lw = 2.8 if name.startswith("P3") else 1.6
        ax.plot(angles, vals, color=color, linewidth=lw)
        ax.fill(angles, vals, color=color, alpha=0.10 if name.startswith("P3") else 0.03)
    fig.tight_layout(pad=0.2)
    fig.savefig(HERE / "fig_radar_ppt.png", dpi=260, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("saved fig_radar_ppt.png")


if __name__ == "__main__":
    main()
