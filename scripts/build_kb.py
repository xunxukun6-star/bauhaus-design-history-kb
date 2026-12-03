#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""构建包豪斯专题知识库数据文件。
输入: kb_entities.py / kb_relations.py / kb_sources.py
输出: data/knowledge_base.json, data/entities.csv, data/relations.csv, data/sources.csv, data/stats.json
"""
import json, csv, os, sys
from collections import Counter, defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kb_entities import ENTITIES
from kb_relations import RELATIONS
from kb_sources import SOURCES_DICT, FIELDS as SOURCE_FIELDS

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(BASE, "data")
os.makedirs(DATA, exist_ok=True)

# ---------- 1. 完整性校验 ----------
ids = [e["id"] for e in ENTITIES]
assert len(ids) == len(set(ids)), "实体ID重复"
idset = set(ids)
dangling = []
for r in RELATIONS:
    for side in ("subj", "obj"):
        if r[side] not in idset:
            dangling.append((r[side], r["src"], side))
assert not dangling, f"存在悬空引用: {dangling}"
srcids = {s["id"] for s in SOURCES_DICT}
bad_src = [e for e in ENTITIES if e["src"].split("@")[0] not in srcids]
bad_src += [r for r in RELATIONS if r["src"].split("@")[0] not in srcids]
assert not bad_src, f"存在无效出处: {bad_src[:3]}"

# ---------- 2. 构建知识元索引（含关系度） ----------
degree = defaultdict(int)
for r in RELATIONS:
    degree[r["subj"]] += 1
    degree[r["obj"]] += 1

for e in ENTITIES:
    e["degree"] = degree[e["id"]]
    e["knowledge_unit_id"] = "KU-" + e["id"].upper().replace("_", "-")

for i, r in enumerate(RELATIONS, 1):
    r["relation_id"] = f"REL-{i:03d}"

# ---------- 3. 统计 ----------
type_dist = dict(Counter(e["type"] for e in ENTITIES))
pred_dist = dict(Counter(r["pred"] for r in RELATIONS))
conf_dist = dict(Counter(e["conf"] for e in ENTITIES))
page_dist = dict(Counter(e["src"].split("@")[1] if "@" in e["src"] else "—" for e in ENTITIES))
# 实体出处分布 与 关系出处分布 分别统计，避免把二者混为一谈
entity_source_usage = dict(Counter(e["src"].split("@")[0] for e in ENTITIES))
relation_source_usage = dict(Counter(r["src"].split("@")[0] for r in RELATIONS))
source_layer = dict(Counter(s["id"][0] for s in SOURCES_DICT))
source_verify = dict(Counter(s["status"] for s in SOURCES_DICT))

# 图网络指标
import networkx as nx
G = nx.DiGraph()
G.add_nodes_from(ids)
G.add_edges_from((r["subj"], r["obj"]) for r in RELATIONS)
stats = {
    "专题": "包豪斯(1919—1933)及其国际传播",
    "知识元总数": len(ENTITIES),
    "知识关系总数": len(RELATIONS),
    "文献来源总数": len(SOURCES_DICT),
    "实体类型分布": type_dist,
    "关系类型分布": pred_dist,
    "知识元置信度分布": conf_dist,
    "图谱节点数": G.number_of_nodes(),
    "图谱边数": G.number_of_edges(),
    "图谱连通分量数": nx.number_weakly_connected_components(G),
    "最大连通分量节点数": max(len(c) for c in nx.weakly_connected_components(G)),
    "平均度": round(sum(degree.values()) / len(ids), 2),
    "实体出处分布": entity_source_usage,
    "关系出处分布": relation_source_usage,
    "文献来源分层": source_layer,
    "文献核验级别分布": source_verify,
    "核验": {"悬空引用": len(dangling), "无效出处": len(bad_src)},
}

# ---------- 4. 输出 ----------
kb = {
    "meta": {
        "title": "包豪斯(1919—1933)及其国际传播·设计史论专题知识库",
        "topic": "Bauhaus and Its International Diffusion",
        "version": "1.1",
        "built_by": "人机协同：MinerU解析 + AI知识元抽取 + 人工核验纠偏",
        "source_policy": "扩展著录层(P08—P14/S06—S10/D01—D04)经合法渠道核验书目与获取地址，仅作著录与交叉核对，未直接用于抽取史实知识元",
        "source_corpus": "《世界设计史》I、II 分章PDF，MinerU vlm 解析 content_list.json",
    },
    "sources": SOURCES_DICT,
    "entities": ENTITIES,
    "relations": RELATIONS,
    "statistics": stats,
}

with open(os.path.join(DATA, "knowledge_base.json"), "w", encoding="utf-8") as f:
    json.dump(kb, f, ensure_ascii=False, indent=2)

def dump_csv(filename, rows, fields):
    with open(os.path.join(DATA, filename), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)

dump_csv("entities.csv", ENTITIES,
         ["knowledge_unit_id", "id", "label", "en", "aliases", "type", "dates", "desc", "src", "conf", "degree"])
dump_csv("relations.csv", RELATIONS,
         ["relation_id", "subj", "pred", "obj", "src", "note", "conf"])
dump_csv("sources.csv", SOURCES_DICT, SOURCE_FIELDS)

with open(os.path.join(DATA, "stats.json"), "w", encoding="utf-8") as f:
    json.dump(stats, f, ensure_ascii=False, indent=2)

print(json.dumps(stats, ensure_ascii=False, indent=2))
