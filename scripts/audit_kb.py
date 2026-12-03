#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""知识库质量审计：完整性、出处页码、关系槽位、方向、重复与自环。

可直接对 data/knowledge_base.json 运行，也可由 build_kb.py 在写出前调用：
    python scripts/audit_kb.py
"""
import json
import os
import re
import sys
from collections import Counter, defaultdict

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(BASE, "data", "knowledge_base.json")
CORPUS = os.path.join(BASE, "corpus")

EXPECTED_PREDS = {
    "师承/影响", "提出/阐释", "任职/参与", "设计/创作", "成员/归属",
    "演变/转化", "批评/回应", "著录/引证", "合作", "流散/传播",
    "组成部分", "课程/教学", "实践/产出", "展览/展示", "所在地", "发生于", "参与",
}
NON_PLACE = {"人物", "作品/器物", "概念", "流派/运动", "机构", "事件", "文献", "课程/工作室", "学术数据库"}
SLOTS = {
    "任职/参与": ({"人物", "机构", "流派/运动"}, {"机构", "课程/工作室", "事件", "流派/运动"}),
    "设计/创作": ({"人物", "机构", "课程/工作室"}, {"作品/器物", "文献"}),
    "成员/归属": ({"人物", "机构"}, {"机构", "流派/运动"}),
    "组成部分": ({"机构", "流派/运动", "事件"}, {"机构", "课程/工作室", "流派/运动", "事件"}),
    "课程/教学": ({"人物", "机构"}, {"课程/工作室", "机构", "概念"}),
    "实践/产出": ({"课程/工作室", "人物", "机构"}, {"作品/器物", "文献"}),
    "展览/展示": ({"事件"}, {"作品/器物", "人物", "机构", "概念"}),
    "所在地": ({"机构"}, {"地点"}),
    "发生于": ({"事件"}, {"地点"}),
    "参与": ({"人物", "机构", "流派/运动", "课程/工作室"}, {"事件"}),
    "师承/影响": (NON_PLACE, NON_PLACE),
    "提出/阐释": (NON_PLACE, NON_PLACE),
    "演变/转化": (NON_PLACE, NON_PLACE),
    "批评/回应": (NON_PLACE, NON_PLACE),
    "合作": (NON_PLACE, NON_PLACE),
    "流散/传播": (NON_PLACE, NON_PLACE | {"地点"}),
    # 著录/引证的主体可为：文献/数据库（图录、论文、数据库著录对象）、
    # 学者本人（Wingler 等著录包豪斯）、丛书等出版物载体（包豪斯丛书收录各册）。
    "著录/引证": ({"文献", "学术数据库", "人物", "作品/器物"}, NON_PLACE),
}


def audit_data(kb):
    errors = []
    entities = kb.get("entities", [])
    relations = kb.get("relations", [])
    sources = kb.get("sources", [])
    ids = [e.get("id") for e in entities]
    idset = set(ids)
    srcids = {s.get("id") for s in sources}

    if len(ids) != len(idset):
        errors.append("实体ID重复")
    if any(not e.get("id") for e in entities):
        errors.append("存在空实体ID")

    etypes = {e["id"]: e.get("type") for e in entities if e.get("id") in idset}
    required_entity = {"id", "label", "en", "aliases", "type", "dates", "desc", "src", "conf", "module", "period", "region"}
    for e in entities:
        missing = required_entity - set(e)
        if missing:
            errors.append(f"{e.get('id')}: 缺少字段 {sorted(missing)}")
        if e.get("conf") not in {"high", "medium", "low"}:
            errors.append(f"{e.get('id')}: 非法置信度 {e.get('conf')}")
        if not isinstance(e.get("aliases"), list):
            errors.append(f"{e.get('id')}: aliases 不是数组")

    # 校验来源ID与教材页码；扩展著录层的 @cat/@collection 等不要求教材页码。
    page_cache = {}
    def page_exists(src):
        m = re.match(r"^(WD\d+)@p(\d+)$", src or "")
        if not m:
            return True
        sid, page = m.group(1), int(m.group(2))
        key = (sid, page)
        if key not in page_cache:
            files = [f for f in os.listdir(CORPUS) if f.startswith("ch" + sid[2:] + "_") and f.endswith(".txt")] if os.path.isdir(CORPUS) else []
            if not files:
                page_cache[key] = False
            else:
                with open(os.path.join(CORPUS, files[0]), encoding="utf-8") as f:
                    page_cache[key] = f"===== PAGE {page} =====" in f.read()
        return page_cache[key]

    for e in entities:
        src = e.get("src", "")
        if src.split("@")[0] not in srcids:
            errors.append(f"{e.get('id')}: 无效来源 {src}")
        elif not page_exists(src):
            errors.append(f"{e.get('id')}: 页码不存在 {src}")

    seen_preds = set()
    exact = defaultdict(list)
    degree = Counter()
    for r in relations:
        rid = r.get("relation_id", "?")
        subj, pred, obj = r.get("subj"), r.get("pred"), r.get("obj")
        seen_preds.add(pred)
        if subj not in idset or obj not in idset:
            errors.append(f"{rid}: 悬空引用 {subj} -> {obj}")
            continue
        degree[subj] += 1
        degree[obj] += 1
        if subj == obj:
            errors.append(f"{rid}: 自环 {subj}")
        if r.get("conf") not in {"high", "medium", "low"}:
            errors.append(f"{rid}: 非法置信度 {r.get('conf')}")
        src = r.get("src", "")
        if src.split("@")[0] not in srcids:
            errors.append(f"{rid}: 无效来源 {src}")
        elif not page_exists(src):
            errors.append(f"{rid}: 页码不存在 {src}")
        if pred in SLOTS:
            allowed_subj, allowed_obj = SLOTS[pred]
            if etypes[subj] not in allowed_subj or etypes[obj] not in allowed_obj:
                errors.append(f"{rid}: 槽位违规 {etypes[subj]} --{pred}--> {etypes[obj]}")
        exact[(subj, pred, obj, src, r.get("note"))].append(rid)

    if seen_preds != EXPECTED_PREDS:
        errors.append(f"关系类型不完整: 缺少 {sorted(EXPECTED_PREDS - seen_preds)}; 多出 {sorted(seen_preds - EXPECTED_PREDS)}")
    for key, rids in exact.items():
        if len(rids) > 1:
            errors.append(f"完全重复关系: {rids} {key[:3]}")
    isolated = [eid for eid in ids if degree[eid] == 0]
    if isolated:
        errors.append(f"孤立知识元 {len(isolated)}: {isolated}")

    return errors, {
        "知识元": len(entities),
        "知识关系": len(relations),
        "关系类型": len(seen_preds),
        "唯一有向边": len({(r.get("subj"), r.get("obj")) for r in relations}),
        "多关系节点对": sum(v > 1 for v in Counter((r.get("subj"), r.get("obj")) for r in relations).values()),
        "孤立知识元": len(isolated),
        "审计问题": len(errors),
    }


def main():
    with open(DATA, encoding="utf-8") as f:
        kb = json.load(f)
    errors, stats = audit_data(kb)
    print(json.dumps(stats, ensure_ascii=False, indent=2))
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    print("审计通过：完整性、出处页码、关系槽位、自环、完全重复与孤立节点均无问题。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
