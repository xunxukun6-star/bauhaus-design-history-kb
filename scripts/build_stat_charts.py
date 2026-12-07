#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成统计图表（图4）：把 stats.json 中的真实分布数据可视化。

包含 4 个子图：
  (a) 实体类型分布（10 类，横向条形）
  (b) 关系类型分布（17 类，横向条形）
  (c) 知识元置信度分布（high/medium/low，饼图）
  (d) 文献来源分层 + 关系出处分布（双栏条形）

数据全部来自 data/stats.json，不引入任何外部或估算数字。
输出：figures/fig5_statistics.png（并复制到 docs/figures/）。
"""
import json, os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(BASE, "data")
FIG = os.path.join(BASE, "figures")
DOCFIG = os.path.join(BASE, "docs", "figures")
os.makedirs(FIG, exist_ok=True)
os.makedirs(DOCFIG, exist_ok=True)

# 中文字体：优先微软雅黑，回退到任一可用 CJK 字体
candidates = ["Microsoft YaHei", "SimHei", "SimSun", "Noto Sans CJK SC", "KaiTi"]
available = {f.name for f in font_manager.fontManager.ttflist}
font = next((c for c in candidates if c in available), "DejaVu Sans")
plt.rcParams["font.sans-serif"] = [font]
plt.rcParams["axes.unicode_minus"] = False

s = json.load(open(os.path.join(DATA, "stats.json"), encoding="utf-8"))

fig = plt.figure(figsize=(15, 11), facecolor="white")
gs = fig.add_gridspec(2, 2, hspace=0.42, wspace=0.28,
                      top=0.92, bottom=0.06, left=0.08, right=0.97)
fig.suptitle("包豪斯专题知识库结构统计（225 知识元 / 362 关系 / 39 来源）",
             fontsize=17, fontweight="bold")


def barh(ax, data, color, title, xlabel, sort=True):
    items = list(data.items())
    if sort:
        items.sort(key=lambda kv: kv[1])
    labels = [k for k, _ in items]
    vals = [v for _, v in items]
    y = range(len(labels))
    ax.barh(list(y), vals, color=color, edgecolor="white", height=0.72)
    ax.set_yticks(list(y))
    ax.set_yticklabels(labels, fontsize=9.5)
    ax.set_xlabel(xlabel, fontsize=9.5)
    ax.set_title(title, fontsize=12, fontweight="bold", pad=8)
    ax.grid(axis="x", alpha=0.25, linestyle="--")
    ax.set_axisbelow(True)
    for spine in ["top", "right"]:
        ax.spines[spine].set_visible(False)
    for yi, v in zip(y, vals):
        ax.text(v + max(vals) * 0.012, yi, str(v), va="center", fontsize=8.5)


# (a) 实体类型分布
ax1 = fig.add_subplot(gs[0, 0])
barh(ax1, s["实体类型分布"], "#2E6F9E", "(a) 实体类型分布（10 类）", "知识元数量")

# (b) 关系类型分布
ax2 = fig.add_subplot(gs[0, 1])
barh(ax2, s["关系类型分布"], "#B0523A", "(b) 关系类型分布（17 类）", "关系数量")

# (c) 置信度分布（饼图）
ax3 = fig.add_subplot(gs[1, 0])
conf = s["知识元置信度分布"]
order = ["high", "medium", "low"]
vals = [conf[k] for k in order]
colors = ["#2E6F9E", "#6FA3C7", "#C9DCE8"]
wedges, texts, autotexts = ax3.pie(
    vals, labels=["high", "medium", "low"], autopct="%1.1f%%",
    colors=colors, startangle=90, textprops={"fontsize": 10},
    wedgeprops={"edgecolor": "white", "linewidth": 1.5})
for t in autotexts:
    t.set_fontsize(9.5)
ax3.set_title("(c) 知识元置信度分布（证据派生）", fontsize=12, fontweight="bold", pad=8)
ax3.text(0, -1.35,
         "high %d / medium %d / low %d" % tuple(vals),
         ha="center", fontsize=9.5, transform=ax3.transData)

# (d) 来源分层 + 关系出处分布
ax4 = fig.add_subplot(gs[1, 1])
layer = s["文献来源分层"]
labels = ["W 教材章", "P 一手图录/原典", "S 专题研究", "D 数据库"]
lvals = [layer.get("W", 0), layer.get("P", 0), layer.get("S", 0), layer.get("D", 0)]
y = range(len(labels))
ax4.barh(list(y), lvals, color="#3E8E7E", edgecolor="white", height=0.65)
ax4.set_yticks(list(y))
ax4.set_yticklabels(labels, fontsize=9.5)
ax4.set_xlabel("来源项数", fontsize=9.5)
ax4.set_title("(d) 文献来源分层（39 项）", fontsize=12, fontweight="bold", pad=8)
for yi, v in zip(y, lvals):
    ax4.text(v + 0.4, yi, str(v), va="center", fontsize=9)
ax4.grid(axis="x", alpha=0.25, linestyle="--")
ax4.set_axisbelow(True)
for sp in ["top", "right"]:
    ax4.spines[sp].set_visible(False)
# 关系出处注记
dist = s["关系出处分布"]
wd21 = dist.get("WD21", 0)
total_rel = s["知识关系总数"]
ax4.text(0.5, -0.30,
         "关系出处高度集中：WD21 占 %d/%d（%.1f%%）" % (wd21, total_rel, wd21 / total_rel * 100),
         transform=ax4.transAxes, ha="center", fontsize=9.5, color="#8B3A2E",
         bbox=dict(boxstyle="round,pad=0.35", facecolor="#FDF2EC", edgecolor="#D9A38C"))

out = os.path.join(FIG, "fig5_statistics.png")
plt.savefig(out, dpi=180, bbox_inches="tight")
plt.close(fig)
import shutil
shutil.copyfile(out, os.path.join(DOCFIG, "fig5_statistics.png"))
print("已生成:", out)
print("字体:", font)
