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
    "文献": "#7F8C8D", "地点": "#34495E", "学术数据库": "#1F618D",
    "课程/工作室": "#117864",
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
    active = {n for u, v in G.edges() for n in (u, v)}
    if preds and len(active) <= 90:
        # 局部子图展示全部有边节点，避免只取最大分量而遗漏传播支线
        SG = G.subgraph(active).copy()
    else:
        core = max(nx.weakly_connected_components(G), key=len)
        SG = G.subgraph(core).copy()
    pos = nx.spring_layout(SG, seed=seed, k=0.55, iterations=260)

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

# 图2: 师承影响 + 批评回应（纸面用核心子图，仓库另存完整支线版）
G2 = build_graph({"师承/影响", "批评/回应"})
core2 = {n for n, d in G2.degree() if d >= 2}
draw(G2.subgraph(core2).copy(), "隐性师承与批判性对话核心子图（师承/影响 · 批评/回应）", "fig2_influence_critique.png",
     figsize=(17, 11), preds={"师承/影响", "批评/回应"}, seed=11)
draw(G2, "隐性师承与批判性对话完整支线图（师承/影响 · 批评/回应）", "fig2b_influence_full.png",
     figsize=(18, 12), preds={"师承/影响", "批评/回应"}, seed=11)

# 图3: 流散传播 + 演变转化
G3 = build_graph({"流散/传播", "演变/转化"})
draw(G3, "跨时期演变与国际传播子图（演变/转化 · 流散/传播）", "fig3_diffusion.png",
     figsize=(16, 10), preds={"流散/传播", "演变/转化"}, seed=3)

# 图4: 著录/引证层（含第二轮扩展著录来源）——局部高清子图
def draw_citation_subgraph(outname="fig4_citation_layer.png"):
    preds = {"著录/引证"}
    nodes = set()
    edges = []
    for r in relations:
        if r["pred"] in preds:
            nodes.add(r["subj"]); nodes.add(r["obj"])
            edges.append((r["subj"], r["obj"], r["note"]))
    # 仅保留与扩展著录层直接相关及其直接邻居的子网，保证局部清晰
    focal = {"moma_bauhaus_1938", "vision_in_motion", "lilly_reich_study", "bauhaus_archiv_db"}
    keep = set(focal)
    for u, v, _ in edges:
        if u in focal or v in focal:
            keep.add(u); keep.add(v)
    sub_edges = [(u, v) for u, v, _ in edges if u in keep and v in keep]
    G = nx.DiGraph()
    for n in keep:
        G.add_node(n, label=entities[n]["label"], type=entities[n]["type"])
    G.add_edges_from(sub_edges)

    fig, ax = plt.subplots(figsize=(16, 10.5), dpi=220)
    fig.patch.set_facecolor("white"); ax.set_facecolor("white")
    # 手动布局：左侧芝加哥线 / 右侧 MoMA—档案馆线 / 下方女性研究线，避免标签互相压叠
    pos = {
        "moma_bauhaus_1938": (0.1, 0.15),
        "bauhausbücher": (-1.35, 1.25),
        "bauhaus": (1.85, 0.95),
        "gropius": (0.35, -1.35),
        "bauhaus_archiv_db": (2.15, -0.75),
        "vision_in_motion": (-2.35, 0.95),
        "new_bauhaus": (-3.25, -0.25),
        "moholy": (-2.55, 2.05),
        "lilly_reich_study": (-2.35, -1.85),
        "lilly_reich": (-0.95, -2.15),
    }
    pos = {n: pos.get(n, (0.0, 0.0)) for n in G.nodes()}
    label_pos = {n: (x, y - 0.30) for n, (x, y) in pos.items()}
    colors = [TYPE_COLOR.get(G.nodes[n]["type"], "#95A5A6") for n in G.nodes()]
    sizes = [520 + 130 * G.degree(n) for n in G.nodes()]
    nx.draw_networkx_edges(G, pos, ax=ax, edge_color="#7F8C8D", width=1.6,
                           alpha=0.7, arrows=True, arrowsize=13,
                           connectionstyle="arc3,rad=0.08")
    nx.draw_networkx_nodes(G, pos, ax=ax, node_color=colors, node_size=sizes,
                           alpha=0.92, edgecolors="white", linewidths=1.2)
    nx.draw_networkx_labels(G, label_pos,
                            labels={n: G.nodes[n]["label"] for n in G.nodes()},
                            ax=ax, font_size=10.5, font_family="Microsoft YaHei",
                            font_weight="bold",
                            bbox=dict(boxstyle="round,pad=0.28", fc="white",
                                      ec="none", alpha=0.9))
    ax.set_title("著录/引证层：核心文献与扩展著录来源（含学术数据库）",
                 fontsize=16, fontweight="bold", pad=16)
    legend = [Line2D([0], [0], marker="o", color="w", markerfacecolor=c,
                     markersize=10, label=t) for t, c in TYPE_COLOR.items()
              if any(G.nodes[n]["type"] == t for n in G.nodes())]
    ax.legend(handles=legend, loc="upper left", fontsize=10, frameon=True,
              title="实体类型", title_fontsize=11)
    ax.axis("off"); plt.tight_layout()
    out = os.path.join(FIG, outname)
    plt.savefig(out, dpi=220, bbox_inches="tight", facecolor="white")
    plt.close()
    print(f"已生成: {out}  (节点{len(G)}, 边{G.number_of_edges()})")

draw_citation_subgraph()
