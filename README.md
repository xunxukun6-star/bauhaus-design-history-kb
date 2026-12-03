# 包豪斯（1919—1933）及其国际传播 · 设计史论专题知识库

本课程作业配套的知识库仓库。以《世界设计史》（I、II）为原始语料，构建聚焦包豪斯的设计史论知识库，并承载任务一《设计史论知识库建设报告》与任务二《专题史论论文》的全部数据与文档。

> **数据规模（v1.1）**：173 条知识元 · 196 条知识关系 · 39 项分层著录文献来源
> **来源类型**：教材章节 11 · 一手原典/图录/实物 14 · 权威专题研究 10 · 学术数据库/图像著录 4
> **核验结果**：悬空引用 0 · 无效出处 0 · A 级来源 30 / B 级来源 9

## 目录结构

```
.
├── data/
│   ├── knowledge_base.json   # 知识库单一数据源（meta/sources/entities/relations/statistics）
│   ├── entities.csv          # 知识元表（173 条，9 类）
│   ├── relations.csv         # 知识关系表（196 条，10 类）
│   ├── sources.csv           # 分层来源表（39 项，含 access 获取地址与 status 核验级别）
│   └── stats.json            # 统计指标（实体/关系出处分布分列）
├── scripts/
│   ├── extract_corpus.py     # 从 MinerU 解析结果提取语料
│   ├── kb_entities.py        # 实体定义（含出处标注）
│   ├── kb_relations.py       # 关系定义（10 类关系）
│   ├── kb_sources.py         # 来源定义（WD/P/S/D 四层 + A/B 核验级别）
│   ├── build_kb.py           # 主构建脚本（含完整性校验）
│   ├── visualize.py          # 静态知识图谱生成（4 张 PNG）
│   ├── build_interactive.py  # 交互式动态知识元图谱生成（单文件 HTML）
│   └── build_report.py       # Markdown→Word 转换（支持传入输入/输出路径）
├── corpus/                   # 11 章解析语料（txt）
├── figures/                  # 4 张静态知识图谱（PNG，含著录层局部子图）
├── docs/
│   ├── report.md             # 任务一《设计史论知识库建设报告》Markdown 源稿
│   ├── 设计史论知识库建设报告.docx  # 任务一提交的 Word 报告
│   ├── paper.md              # 任务二《专题史论论文》Markdown 源稿
│   ├── 专题史论论文.docx     # 任务二提交的 Word 论文
│   └── knowledge_graph.html  # 交互式动态知识元图谱（与根目录 index.html 同源副本）
├── index.html                # 动态图谱入口（GitHub Pages 根 URL 直接访问）
├── PUSH_INSTRUCTIONS.md      # GitHub 推送说明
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

# 6. 生成交互式动态知识元图谱（同时写 docs/ 与根目录 index.html）
python scripts/build_interactive.py
```

## 动态知识元链接

| 用途 | 位置 |
|---|---|
| 本地离线打开 | `index.html`（双击）或 `docs/knowledge_graph.html` |
| 推送后在线访问 | `https://xunxukun6-star.github.io/bauhaus-design-history-kb/`（仓库 Settings → Pages → Deploy from branch `main` / root） |
| 仓库内查验 | `https://github.com/xunxukun6-star/bauhaus-design-history-kb` |

单文件、零外部依赖，内嵌 173 知识元 / 196 关系 / 39 来源，数据由 `data/knowledge_base.json` 生成。点击节点可查看锚点 `KU-` 编号、别名、年代、史实描述、`来源ID@页码` 出处与置信度；点击出处可打开来源登记卡（含书目与合法获取地址）；关系列表可跳转对端知识元，逐条核对 `REL-` 编号。另支持按 9 类实体 / 10 类关系 / 三级置信度筛选、搜索定位、一阶邻居聚焦与导出当前视图 SVG。静态 PNG 用于纸面报告插图，交互页用于在线复核，二者编号完全一致。

## 知识标准

- **知识元**：具名实体 + 独立史实断言；11 字段著录，含唯一 ID 与 `来源ID@页码`（或 `@条目`）级出处。
- **实体分类**：人物 / 作品器物 / 概念 / 流派运动 / 机构 / 事件 / 文献 / 地点 / 学术数据库（9 类）。
- **关系类型**：师承影响 / 提出阐释 / 任职参与 / 设计创作 / 成员归属 / 演变转化 / 批评回应 / 著录引证 / 合作 / 流散传播（10 类）。
- **双层来源**：事实语料层（教材章节，用于抽取史实断言）与扩展著录层（一手图录、原典、专题研究、学术数据库，经书目核验，用于交叉核对与著录关系）。扩展层分 A/B 核验级别，B 级仅登记书目、不生成史实断言。
- **核验**：实体消歧（同名限定、异译统一）、置信度分级（high/medium/low）、自动校验 + 人工语义复核；统计口径分列「实体出处分布」与「关系出处分布」。

## 知识发现示例

1. **隐性师承链**：李西茨基 → 莫霍利·纳吉 → 拜耳 / 奇肖尔德 → 芝加哥设计学校。
2. **概念流变**：总体艺术（1919） → 艺术与技术结合（1923） → 批量化生产范本（德绍时期）。
3. **文本互文**：包豪斯丛书的「自我著录」与 Wingler / Whitford 等研究的「他者著录」双层结构。
4. **研究盲区**：65 位人物中女性仅 8 位且多为助手角色，印证性别视角下的叙事边缘化。
5. **来源偏倚可定位**：WD21 占 164/196 条关系出处；Bauhaus-Archiv 数据库与 MoMA 1938 图录正好对应证据最薄弱的「国际传播」环节，引导第二轮扩展著录。

## 伦理与隐私

本仓库不包含任何 API Key 或凭据。语料来自课程指定教材，仅用于课程学习；引用出处已标注至章节页码级。扩展著录来源的获取地址均为机构官网、开放档案与图书馆索引等合法渠道，未使用绕授权分发的镜像站点。

---

*生成方式：MinerU 解析 + AI 辅助抽取与书目线索汇总 + 人工核验纠偏（v1.1 第二轮迭代）*
