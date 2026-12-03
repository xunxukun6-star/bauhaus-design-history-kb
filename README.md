# 包豪斯（1919—1933）及其国际传播 · 设计史论专题知识库

本课程作业配套的知识库仓库。以《世界设计史》（I、II）为原始语料，构建聚焦包豪斯的设计史论知识库，并承载任务一《设计史论知识库建设报告》与任务二《专题史论论文》的全部数据与文档。

> **数据规模**：169 条知识元 · 188 条知识关系 · 23 项文献来源
> **核验结果**：悬空引用 0 · 无效出处 0

## 目录结构

```
.
├── data/
│   ├── knowledge_base.json   # 知识库单一数据源（meta/sources/entities/relations/statistics）
│   ├── entities.csv          # 知识元表（169 条）
│   ├── relations.csv         # 知识关系表（188 条）
│   ├── sources.csv           # 文献来源表（23 项）
│   └── stats.json            # 统计指标
├── scripts/
│   ├── extract_corpus.py     # 从 MinerU 解析结果提取语料
│   ├── kb_entities.py        # 实体定义（含出处标注）
│   ├── kb_relations.py       # 关系定义（10 类关系）
│   ├── kb_sources.py         # 来源定义
│   ├── build_kb.py           # 主构建脚本（含完整性校验）
│   ├── visualize.py          # 知识图谱生成
│   └── build_report.py       # Markdown→Word 转换（支持传入输入/输出路径）
├── corpus/                   # 11 章解析语料（txt）
├── figures/                  # 3 张知识图谱（PNG）
├── docs/
│   ├── report.md             # 任务一《设计史论知识库建设报告》Markdown 源稿
│   ├── 设计史论知识库建设报告.docx  # 任务一提交的 Word 报告
│   ├── paper.md              # 任务二《专题史论论文》Markdown 源稿
│   └── 专题史论论文.docx     # 任务二提交的 Word 论文
└── .gitignore                # 排除敏感文件
```

## 复现方法

```bash
# 1. 从 MinerU 解析结果提取语料（需本地有解析输出目录）
python scripts/extract_corpus.py

# 2. 构建知识库（自动校验悬空引用与出处合法性）
python scripts/build_kb.py

# 3. 生成知识图谱
python scripts/visualize.py

# 4. 生成任务一 Word 报告（默认参数）
python scripts/build_report.py

# 5. 生成任务二 Word 论文（传入 Markdown 与输出路径）
python scripts/build_report.py docs/paper.md docs/专题史论论文.docx
```

## 知识标准

- **知识元**：具名实体 + 独立史实断言；11 字段著录，含唯一 ID 与 `来源ID@页码` 级出处。
- **实体分类**：人物 / 作品器物 / 概念 / 流派运动 / 机构 / 事件 / 文献 / 地点（8 类）。
- **关系类型**：师承影响 / 提出阐释 / 任职参与 / 设计创作 / 成员归属 / 演变转化 / 批评回应 / 著录取证 / 合作 / 流散传播（10 类）。
- **核验**：实体消歧（同名限定、异译统一）、置信度分级（high/medium/low）、自动校验 + 人工语义复核。

## 知识发现示例

1. **隐性师承链**：李西茨基 → 莫霍利·纳吉 → 拜耳 / 奇肖尔德 → 芝加哥设计学校。
2. **概念流变**：总体艺术（1919） → 艺术与技术结合（1923） → 批量化生产范本（德绍时期）。
3. **文本互文**：包豪斯丛书的「自我著录」与 Wingler / Whitford 等研究的「他者著录」双层结构。
4. **研究盲区**：65 位人物中女性仅 8 位且多为助手角色，印证性别视角下的叙事边缘化。

## 伦理与隐私

本仓库不包含任何 API Key 或凭据。语料来自课程指定教材，仅用于课程学习；引用出处已标注至章节页码级。

---

*生成方式：MinerU 解析 + AI 辅助抽取 + 人工核验纠偏*
