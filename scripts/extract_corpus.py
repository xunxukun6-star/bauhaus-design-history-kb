#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""从 MinerU content_list.json 提取纯文本语料，按页组织。"""
import json, glob, os, re

BASE = r"D:/Users/lenovo/Desktop/世界设计史/MinerU_Output"
OUT = r"D:/copy/文件/2026-12-02-22-49-10/bauhaus_kb/corpus"
os.makedirs(OUT, exist_ok=True)

# 关键章节 UUID -> 简称
CHAPTERS = {
    "35588263": "ch21_魏玛德国",       # 包豪斯核心
    "c7270dbb": "ch20_苏联",           # 构成主义
    "4cd3d9ff": "ch22_法国",           # 风格派/纯粹主义/柯布西耶
    "73de2139": "ch28_美国",           # 包豪斯移民美国
    "2f835001": "ch10_手工艺理想",     # 前史 莫里斯
    "38d1aafc": "ch12_新艺术",         # 前史
    "1295ef34": "ch17_欧美现代设计",   # 现代主义背景
    "a0eb32fc": "ch18_先锋派",         # 达达/超现实
    "f749f389": "ch25_中欧和东欧",
    "4bc8bd2c": "ch27_意大利德国苏联葡萄牙",
    "806dc397": "ch37_二战时期",
}

def extract(fp):
    data = json.load(open(fp, encoding="utf-8"))
    pages = {}
    for item in data:
        if item.get("type") != "text":
            continue
        t = item.get("text", "").strip()
        if not t:
            continue
        p = item.get("page_idx", 0)
        pages.setdefault(p, []).append(t)
    lines = []
    for p in sorted(pages):
        lines.append(f"\n===== PAGE {p+1} =====")
        lines.append("\n".join(pages[p]))
    return "\n".join(lines)

records = []
for vol in ["世界设计史I_章节切分", "世界设计史II_章节切分"]:
    for f in sorted(glob.glob(os.path.join(BASE, vol, "*_content_list.json"))):
        uid = os.path.basename(f)[:8]
        if uid not in CHAPTERS:
            continue
        text = extract(f)
        name = CHAPTERS[uid]
        outp = os.path.join(OUT, name + ".txt")
        with open(outp, "w", encoding="utf-8") as g:
            g.write(text)
        records.append((name, len(text)))

for name, n in sorted(records):
    print(f"{name}: {n} chars")
print(f"TOTAL files: {len(records)}")
