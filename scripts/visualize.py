#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成知识图谱可视化（高清PNG）。
图1: 核心网络全貌（最大连通分量，按实体类型着色）
图2: 师承/影响 + 批评/回应 子图
图3: 流散/传播 + 演变/转化 子图（国际传播脉络）
"""
import json, os, sys
import networkx as nx
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(BASE, "data")
FIG = os.path.join(BASE, "figures")
os.makedirs(FIG, exist_ok=True)

kb = json.load(open(os.path.join(DATA, "knowledge_base.json"), encoding="utf-8"))
entities = {e["id"]: e for e in kb["entities"]}
relations = kb["relations"]

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei"]
plt.rcParams["axes.unicode_minus"] = False

TYPE_COLOR = {
    "人物": "#C0392B", "作品/器物": "#2980B9", "概念": "#8E44AD",
    "流派/运动": "#E67E22", "机构": "#16A085", "事件": "#D4AC0D",
    "文献": "#7F8C8D", "地点": "#34495E",
}
PRED_STYLE = {
    "师承/影响": ("#8E44AD", "solid"), "批评/回应": ("#C0392B", "dashed"),
    "流散/传播": ("#16A085", "solid"), "演变/转化": ("#E67E22", "dashed"),
    "师承/影响+批评/回应": ("#8E44AD", "solid"),
}

def build_graph(preds=None):
    G = nx.DiGraph()
    for e in kb["entities"]:
        G.add_node(e["id"], label=e["label"], type=e["type"])
    for r in relations:
        if preds and r["pred"] not in preds:
            continue
        G.add_edge(r["subj"], r["obj"], pred=r["pred"])
    return G

def draw(G, title, outname, figsize=(16, 11), preds=None, label_top=0, seed=42):
    fig, ax = plt.subplots(figsize=figsize, dpi=200)
    fig.patch.set_facecolor("white")
    ax.set_facecolor("white")
    core = max(nx.weakly_connected_components(G), key=len)
    SG = G.subgraph(core).copy()
    pos = nx.spring_layout(SG, seed=seed, k=0.55, iterations=180)

    node_colors = [TYPE_COLOR.get(SG.nodes[n]["type"], "#95A5A6") for n in SG.nodes()]
    sizes = [180 + 55 * SG.degree(n) for n in SG.nodes()]

    nx.draw_networkx_edges(
        SG, pos, ax=ax,
        edge_color=[PRED_STYLE.get(SG[u][v]["pred"], ("#BDC3C7", "solid"))[0]
                    for u, v in SG.edges()],
        style=[PRED_STYLE.get(SG[u][v]["pred"], ("#BDC3C7", "solid"))[1]
               for u, v in SG.edges()],
        width=1.1, alpha=0.65, arrows=True, arrowsize=9,
        connectionstyle="arc3,rad=0.06",
    )
    nx.draw_networkx_nodes(SG, pos, ax=ax, node_color=node_colors,
                           node_size=sizes, alpha=0.9,
                           edgecolors="white", linewidths=0.8)

    labels = {n: SG.nodes[n]["label"] for n in SG.nodes()}
    nx.draw_networkx_labels(SG, pos, labels=labels, ax=ax,
                            font_size=6.6, font_family="Microsoft YaHei")

    ax.set_title(title, fontsize=16, fontweight="bold", pad=14)
    legend = [Line2D([0], [0], marker="o", color="w", markerfacecolor=c,
                     markersize=10, label=t) for t, c in TYPE_COLOR.items()]
    ax.legend(handles=legend, loc="upper left", fontsize=9, frameon=True,
              title="实体类型", title_fontsize=10)
    ax.axis("off")
    plt.tight_layout()
    out = os.path.join(FIG, outname)
    plt.savefig(out, dpi=200, bbox_inches="tight", facecolor="white")
    plt.close()
    print(f"已生成: {out}  (节点{len(SG)}, 边{SG.number_of_edges()})")
    return out

# 图1: 核心网络全貌
G1 = build_graph()
draw(G1, "包豪斯专题知识库：核心关联网络（最大连通分量）", "fig1_core_network.png",
     figsize=(18, 12), seed=7)

# 图2: 师承影响 + 批评回应
G2 = build_graph({"师承/影响", "批评/回应"})
draw(G2, "隐性师承与批判性对话子图（师承/影响 · 批评/回应）", "fig2_influence_critique.png",
     figsize=(17, 11), seed=11)

# 图3: 流散传播 + 演变转化
G3 = build_graph({"流散/传播", "演变/转化"})
draw(G3, "跨时期演变与国际传播子图（演变/转化 · 流散/传播）", "fig3_diffusion.png",
     figsize=(16, 10), seed=3)
