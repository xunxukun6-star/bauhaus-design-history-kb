#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""构建包豪斯专题知识库数据文件。
输入: kb_entities.py / kb_relations.py / kb_sources.py
输出: data/knowledge_base.json, data/entities.csv, data/relations.csv, data/sources.csv, data/stats.json
"""
import json, csv, os, sys
from collections import Counter, defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kb_entities import ENTITIES as BASE_ENTITIES
from kb_relations import RELATIONS as BASE_RELATIONS
from kb_sources import SOURCES_DICT, FIELDS as SOURCE_FIELDS
from kb_expansion import EXPANSION_ENTITIES, EXPANSION_RELATIONS, EXPANSION_META

# 合并第三轮扩充；保持既有实体与关系顺序，确保 REL 编号稳定
ENTITIES = [dict(e) for e in BASE_ENTITIES]
RELATIONS = [dict(r) for r in BASE_RELATIONS]
for row in EXPANSION_ENTITIES:
    ENTITIES.append(dict(zip(["id","label","en","aliases","type","dates","desc","src","conf"], row)))
for row in EXPANSION_RELATIONS:
    RELATIONS.append(dict(zip(["subj","pred","obj","src","note","conf"], row)))

# ---------- 导航元数据：主题模块 / 时期 / 地域 ----------
def infer_meta(e):
    """生成辅助导航标签；不参与史实断言，只用于图谱筛选与分区。"""
    eid, typ, label = e["id"], e["type"], e["label"]
    text = " ".join([eid, label, e.get("en", ""), e.get("desc", "")]).lower()
    if eid in EXPANSION_META:
        return dict(zip(["module","period","region"], EXPANSION_META[eid]))

    # 主题模块：类型默认值 + 语义关键词覆盖
    module = {
        "人物":"人物与师承", "作品/器物":"作品与器物", "概念":"视觉与版式",
        "流派/运动":"视觉与版式", "机构":"教育制度与课程", "事件":"传播与接受",
        "文献":"档案与文献", "地点":"建筑与空间", "学术数据库":"档案与文献",
        "课程/工作室":"教育制度与课程",
    }.get(typ, "其他")
    if any(k in text for k in ["流散", "赴美", "移居", "国际传播", "芝加哥", "黑山学院", "接受"]):
        module = "传播与接受"
    elif any(k in text for k in ["建筑", "住宅", "厨房", "城市", "校舍", "别墅", "德国馆", "空间"]):
        module = "建筑与空间"
    elif any(k in text for k in ["批量", "工业", "生产", "市场", "公司", "墙纸", "产业", "制造"]):
        module = "生产与产业"
    elif any(k in text for k in ["丛书", "杂志", "文献", "档案", "数据库", "著录", "出版物", "书"]):
        module = "档案与文献"
    elif any(k in text for k in ["版式", "字体", "海报", "摄影", "视觉", "抽象", "构成", "几何", "艺术运动"]):
        module = "视觉与版式"
    elif typ == "人物":
        module = "人物与师承"

    # 时期：优先 explicit dates，再按知识元语义
    dates = e.get("dates", "")
    period = "跨国参照"
    if any(k in dates for k in ["1934", "1937", "1938", "1941", "1944", "1947", "1949"]):
        period = "流散与接受"
    elif any(k in dates for k in ["1932", "1933"]):
        period = "柏林时期"
    elif any(k in dates for k in ["1925", "1926", "1927", "1928", "1929", "1930", "1931"]):
        period = "德绍时期"
    elif any(k in dates for k in ["1919", "1920", "1921", "1922", "1923", "1924"]):
        period = "魏玛时期"
    elif dates and dates != "—" and any(ch.isdigit() for ch in dates):
        period = "前史与思想渊源"
    if any(k in text for k in ["苏联", "构成主义", "vkhutemas", "inkhuk", "proun"]):
        period = "跨国参照"
    if any(k in text for k in ["赴美", "芝加哥", "黑山", "1933年后", "1933年赴"]):
        period = "流散与接受"

    # 地域：主要活动/发生地域，而非国籍
    if eid in {"usa","new_bauhaus","black_mountain","cranbrook","organic_design_exhibition","eva_zeisel","new_york","chicago","black_mountain_town"}:
        region = "美国"
    elif eid in {"ussr","vkhutemas","inkhuk","constructivist_first_group","varvara_stepanova","liubov_popova","workers_club","about_two_squares","proun","productivism","moscow","moscow_exhibition_1930","bauhaus_brigade"}:
        region = "苏联"
    elif eid in {"doesburg","de_stijl","rietveld"}:
        region = "荷兰"
    elif eid in {"switzerland","tschichold"}:
        region = "瑞士"
    elif eid in {"pureism","toward_new_architecture","uam","sad","paris","werkbund_exhibition_1930"}:
        region = "法国"
    elif typ in {"学术数据库","文献"}:
        region = "跨国"
    else:
        region = "德国"
    return {"module":module, "period":period, "region":region}

for e in ENTITIES:
    e.update(infer_meta(e))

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
    "主题模块分布": dict(Counter(e["module"] for e in ENTITIES)),
    "时期分布": dict(Counter(e["period"] for e in ENTITIES)),
    "地域分布": dict(Counter(e["region"] for e in ENTITIES)),
    "孤立知识元数": sum(1 for e in ENTITIES if degree[e["id"]] == 0),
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
        "version": "1.4",
        "built_by": "人机协同：MinerU解析 + AI知识元抽取 + 人工核验纠偏",
        "source_policy": "扩展著录层(P08—P14/S06—S10/D01—D04)经合法渠道核验书目与获取地址，仅作著录与交叉核对，未直接用于抽取史实知识元",
        "source_corpus": "《世界设计史》I、II 分章PDF，MinerU vlm 解析 content_list.json",
    },
    "sources": SOURCES_DICT,
    "entities": ENTITIES,
    "relations": RELATIONS,
    "statistics": stats,
}

# ---------- 5. 关系槽位、页码、自环、完全重复与孤立节点审计 ----------
from audit_kb import audit_data
audit_errors, audit_stats = audit_data(kb)
if audit_errors:
    raise AssertionError("知识库质量审计未通过:\n" + "\n".join(audit_errors))
stats["核验"].update({
    "关系槽位违规": 0,
    "自环": 0,
    "完全重复关系": 0,
    "教材页码错误": 0,
    "唯一有向边": audit_stats["唯一有向边"],
    "多关系节点对": audit_stats["多关系节点对"],
})

with open(os.path.join(DATA, "knowledge_base.json"), "w", encoding="utf-8") as f:
    json.dump(kb, f, ensure_ascii=False, indent=2)

def dump_csv(filename, rows, fields):
    with open(os.path.join(DATA, filename), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)

dump_csv("entities.csv", ENTITIES,
         ["knowledge_unit_id", "id", "label", "en", "aliases", "type", "dates", "desc", "src", "conf", "degree", "module", "period", "region"])
dump_csv("relations.csv", RELATIONS,
         ["relation_id", "subj", "pred", "obj", "src", "note", "conf"])
dump_csv("sources.csv", SOURCES_DICT, SOURCE_FIELDS)

with open(os.path.join(DATA, "stats.json"), "w", encoding="utf-8") as f:
    json.dump(stats, f, ensure_ascii=False, indent=2)

print(json.dumps(stats, ensure_ascii=False, indent=2))
