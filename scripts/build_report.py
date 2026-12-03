#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""将 Markdown 转为格式规范的 Word 文档，并插入知识图谱。
用法: python scripts/build_report.py [输入.md] [输出.docx]
不传参数时默认生成任务一《设计史论知识库建设报告》。"""
import os, re, sys
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MD = sys.argv[1] if len(sys.argv) > 1 else os.path.join(BASE, "docs", "report.md")
OUT = sys.argv[2] if len(sys.argv) > 2 else os.path.join(BASE, "docs", "设计史论知识库建设报告.docx")
if not os.path.isabs(MD):
    MD = os.path.join(BASE, MD)
if not os.path.isabs(OUT):
    OUT = os.path.join(BASE, OUT)

doc = Document()

# 页面设置
for s in doc.sections:
    s.top_margin = Cm(2.5); s.bottom_margin = Cm(2.5)
    s.left_margin = Cm(2.8); s.right_margin = Cm(2.6)

# 正文样式
style = doc.styles["Normal"]
style.font.name = "宋体"
style.font.size = Pt(11)
style.element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
style.paragraph_format.line_spacing = 1.5
style.paragraph_format.space_after = Pt(6)

def set_cn_font(run, font="宋体", size=11, bold=False, color=None):
    run.font.name = font
    run.font.size = Pt(size)
    run.font.bold = bold
    run._element.rPr.rFonts.set(qn("w:eastAsia"), font)
    if color:
        run.font.color.rgb = RGBColor(*color)

def add_heading(text, level):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(14 if level <= 2 else 10)
    p.paragraph_format.space_after = Pt(8)
    sizes = {1: 18, 2: 15, 3: 13}
    fonts = {1: "黑体", 2: "黑体", 3: "黑体"}
    r = p.add_run(re.sub(r"\*\*", "", text))
    set_cn_font(r, fonts.get(level, "黑体"), sizes.get(level, 12), True,
                (0x1F, 0x38, 0x64) if level <= 2 else (0x2C, 0x3E, 0x50))
    if level == 1:
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    return p

def add_para(text, indent=True, bold_lead=False):
    p = doc.add_paragraph()
    if indent:
        p.paragraph_format.first_line_indent = Cm(0.74)
    # 解析粗体 **...**
    parts = re.split(r"(\*\*[^*]+\*\*)", text)
    for part in parts:
        if not part:
            continue
        if part.startswith("**") and part.endswith("**"):
            r = p.add_run(part[2:-2]); set_cn_font(r, "宋体", 11, True)
        else:
            r = p.add_run(part); set_cn_font(r, "宋体", 11)
    return p

def add_table(rows):
    if not rows:
        return
    ncols = max(len(r) for r in rows)
    t = doc.add_table(rows=len(rows), cols=ncols)
    t.style = "Light Grid Accent 1"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, row in enumerate(rows):
        for j in range(ncols):
            cell = t.cell(i, j)
            txt = row[j] if j < len(row) else ""
            cell.text = ""
            p = cell.paragraphs[0]
            r = p.add_run(re.sub(r"\*\*", "", txt))
            set_cn_font(r, "宋体", 9.5, bold=(i == 0))
            if i == 0:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.add_paragraph()

def add_image(path, caption):
    if not os.path.exists(path):
        return
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run()
    r.add_picture(path, width=Cm(15.5))
    cap = doc.add_paragraph()
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cr = cap.add_run(caption)
    set_cn_font(cr, "宋体", 9, False, (0x55, 0x55, 0x55))

# ---------- 解析 Markdown ----------
lines = open(MD, encoding="utf-8").read().split("\n")
i = 0
img_map = {
    "fig1": os.path.join(BASE, "figures", "fig1_core_network.png"),
    "fig2": os.path.join(BASE, "figures", "fig2_influence_critique.png"),
    "fig3": os.path.join(BASE, "figures", "fig3_diffusion.png"),
}
pending_caption = None

while i < len(lines):
    line = lines[i].rstrip()

    # 图片
    m = re.match(r"!\[(.*?)\]\((.*?)\)", line)
    if m:
        path_key = m.group(2)
        key = "fig1" if "fig1" in path_key else ("fig2" if "fig2" in path_key else "fig3")
        # 前一行若为加粗标题行，作为图题
        cap = pending_caption or m.group(1)
        add_image(img_map[key], cap)
        pending_caption = None
        i += 1
        continue

    # 表格（连续以 | 开头的行）
    if line.startswith("|"):
        tbl = []
        while i < len(lines) and lines[i].strip().startswith("|"):
            cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
            if not all(re.fullmatch(r"[\s:\-]+", c) for c in cells):
                tbl.append(cells)
            i += 1
        add_table(tbl)
        continue

    # 标题
    if line.startswith("#"):
        lvl = len(line) - len(line.lstrip("#"))
        add_heading(line.lstrip("# ").strip(), min(lvl, 3))
        i += 1
        continue

    # 分隔线
    if re.fullmatch(r"-{3,}", line.strip()):
        i += 1
        continue

    # 空行
    if not line.strip():
        i += 1
        continue

    # 列表项
    if re.match(r"^\d+\.\s", line) or line.startswith("- "):
        txt = re.sub(r"^(\d+\.\s|-\s)", "", line)
        p = doc.add_paragraph(style="List Number" if re.match(r"^\d+\.", line) else "List Bullet")
        parts = re.split(r"(\*\*[^*]+\*\*)", txt)
        for part in parts:
            if not part: continue
            if part.startswith("**") and part.endswith("**"):
                r = p.add_run(part[2:-2]); set_cn_font(r, "宋体", 11, True)
            else:
                r = p.add_run(part); set_cn_font(r, "宋体", 11)
        pending_caption = None
        i += 1
        continue

    # 图题候选（加粗独占行，如图 1 ...）
    if line.startswith("**图") and line.endswith("**"):
        pending_caption = line.strip("*")
        add_para(line, indent=False)
        i += 1
        continue

    # 普通段落
    add_para(line.strip())
    pending_caption = None
    i += 1

doc.save(OUT)
print("已生成:", OUT)
print("段落数:", len(doc.paragraphs), "表格数:", len(doc.tables))
