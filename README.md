# 包豪斯（1919—1933）及其国际传播 · 设计史论专题知识库

本课程作业配套的知识库仓库。以《世界设计史》（I、II）为原始语料，构建聚焦包豪斯的设计史论知识库，并承载任务一《设计史论知识库建设报告》与任务二《专题史论论文》的全部数据与文档。

> **方法论来源**：[知识蒸馏系统（KDS）](https://github.com/xunxukun6-star/knowledge-distillation-system)——本库的 9 列证据表、`claim_scope` / `independence_group`、置信度派生、五层发现与「Agent 做语义，脚本做机械」契约均参照该系统。

> **数据规模（v1.4）**：225 条知识元 · 362 条知识关系 · 39 项分层著录文献来源
> **结构指标**：10 类实体 · 17 类关系 · 8 个主题模块 · 6 个历史时期 · 7 个地域
> **核验结果**：悬空引用 0 · 无效出处 0 · 孤立知识元 0 · 最大连通分量 225 节点 / 348 边
> **来源类型**：教材章节 11 · 一手原典/图录/实物 14 · 权威专题研究 10 · 学术数据库/图像著录 4（A 级 30 / B 级 9）

## 目录结构

```
.
├── data/
│   ├── knowledge_base.json   # 知识库单一数据源（meta/sources/entities/relations/statistics）
│   ├── entities.csv          # 知识元表（225 条，10 类，含 module/period/region 导航字段）
│   ├── relations.csv         # 知识关系表（362 条，17 类）
│   ├── sources.csv           # 分层来源表（39 项，含 access 获取地址与 status 核验级别）
│   ├── stats.json            # 统计指标（出处、模块、时期、地域、连通性分列）
│   ├── evidence.csv          # 精简证据表（69 条核心关系，9 列逐字引文/claim_scope/独立性分组）
│   ├── evidence_map.csv      # 关系↔证据映射（由 REL 编号回溯原文）
│   └── sources_wishlist.csv  # 待补文献清单（13 项，含 DOI/ISBN，不计入当前统计）
├── scripts/
│   ├── extract_corpus.py     # 从 MinerU 解析结果提取语料
│   ├── kb_entities.py        # 首轮实体定义（含出处标注）
│   ├── kb_relations.py       # 首轮关系定义（10 类关系）
│   ├── kb_sources.py         # 来源定义（WD/P/S/D 四层 + A/B 核验级别）
│   ├── kb_expansion.py       # 第三轮新增实体、关系与导航元数据
│   ├── build_kb.py           # 主构建脚本（合并扩充数据并校验）
│   ├── visualize.py          # 静态知识图谱生成（5 张 PNG）
│   ├── build_stat_charts.py  # 统计图表生成（图4：实体/关系/置信度/来源分布）
│   ├── build_interactive.py  # 四布局交互式动态知识元图谱生成（单文件 HTML）
│   └── build_report.py       # Markdown→Word 转换（支持传入输入/输出路径）
├── corpus/                   # 11 章解析语料（txt）
├── figures/                  # 5 张静态知识图谱 + 1 张结构统计图表（PNG）
├── docs/
│   ├── report.md             # 任务一《设计史论知识库建设报告》Markdown 源稿
│   ├── 设计史论知识库建设报告.docx  # 任务一提交的 Word 报告
│   ├── paper.md              # 任务二《专题史论论文》Markdown 源稿
│   ├── Task2_Paper.docx       # 任务二提交的 Word 论文（专题史论论文）
│   ├── 文献补缺清单.md       # 待补文献的 DOI / ISBN 核验清单（按优先级排序）
│   ├── figures/              # 5 张预览图副本（供 md 在线预览，与 figures/ 内容一致）
│   └── （交互图谱见根目录 index.html）
├── index.html                # 动态图谱入口（GitHub Pages 根 URL 直接访问）
├── Li_Junyu_Bauhaus_to_Black_Mountain_OCR.json    # 用户上传的 OCR 原始解析件（W13 待补来源）
├── Bauhaus_1919-1928_MoMA1938_OCR.json            # MoMA 1938 图录 OCR 原始解析件（P08）
├── Lilly_Reich_Designer_and_Architect_OCR.json    # McQuaid 专著 OCR 原始解析件（S06）
├── PUSH_INSTRUCTIONS.md      # 仓库状态与交付说明
└── .gitignore                # 排除敏感文件
```

## 复现方法

```bash
# 1. 从 MinerU 解析结果提取语料（需本地有解析输出目录）
python scripts/extract_corpus.py

# 2. 构建知识库（自动校验悬空引用、出处合法性与统计口径）
python scripts/build_kb.py

# 3. 生成静态知识图谱
python scripts/visualize.py

# 4. 生成结构统计图表（图4，数据取自 stats.json）
python scripts/build_stat_charts.py

# 5. 生成交互式动态知识元图谱（同时写 docs/ 与根目录 index.html）
python scripts/build_interactive.py

# 6. 生成任务一 Word 报告
python scripts/build_report.py docs/report.md docs/设计史论知识库建设报告.docx

# 6. 生成任务二 Word 论文
python scripts/build_report.py docs/paper.md docs/Task2_Paper.docx
```

## 动态知识元链接

| 用途 | 位置 |
|---|---|
| 本地离线打开 | `index.html`（双击即可） |
| 推送后在线访问 | `https://xunxukun6-star.github.io/bauhaus-design-history-kb/`（仓库 Settings → Pages → Deploy from branch `main` / root） |
| 仓库内查验 | `https://github.com/xunxukun6-star/bauhaus-design-history-kb` |

单文件、零外部依赖，内嵌 225 知识元 / 362 关系 / 39 来源。支持四种布局：**主题模块 / 历史时期 / 地域 / 全局力导向**；可按 10 类实体、17 类关系、三级置信度、主题、时期、地域筛选。分区布局默认只显示区内关系，勾选「跨区连接」可查看跨模块、跨时期、跨地域联系。点击节点可查看 `KU-` 锚点、别名、年代、三维导航标签、描述、`来源ID@页码` 出处与置信度；点击出处打开来源登记卡；关系列表可跳转对端知识元并核对 `REL-` 编号。同一对节点的多种关系以不同曲率曲线分开。静态 PNG 用于纸面报告插图，交互页用于在线复核，二者编号完全一致。

## 知识标准

- **知识元**：具名实体 + 独立史实断言；14 字段著录，含唯一 ID、`来源ID@页码`（或 `@条目`）级出处，以及 module / period / region 三个导航字段。
- **实体分类（10 类）**：人物 / 作品器物 / 概念 / 流派运动 / 机构 / 事件 / 文献 / 地点 / 学术数据库 / 课程与工作室。
- **关系类型（17 类）**：师承影响 / 提出阐释 / 任职参与 / 设计创作 / 成员归属 / 演变转化 / 批评回应 / 著录引证 / 合作 / 流散传播 / 组成部分 / 课程教学 / 实践产出 / 展览展示 / 所在地 / 发生于 / 参与。
- **双层来源**：事实语料层（教材章节，用于抽取史实断言）与扩展著录层（一手图录、原典、专题研究、学术数据库，经书目核验，用于交叉核对与著录关系）。扩展层分 A/B 核验级别，B 级仅登记书目、不生成史实断言。
- **核验**：实体消歧、置信度分级、自动校验 + 人工语义复核；统计口径分列「实体出处分布」「关系出处分布」「主题模块分布」「时期分布」「地域分布」。

## 知识发现示例

1. **隐性师承链**：李西茨基 → 莫霍利·纳吉 → 拜耳 / 奇肖尔德 → 芝加哥设计学校。
2. **概念流变**：总体艺术（1919） → 艺术与技术结合（1923） → 批量化生产范本（德绍时期）。
3. **文本互文**：包豪斯丛书的「自我著录」与 Wingler / Whitford 等研究的「他者著录」双层结构。
4. **研究盲区**：75 位人物中女性 12 位（16.0%），且多为学生、助手或协作者，印证性别视角下的叙事边缘化。
5. **来源偏倚可定位**：WD21 占 278/362 条关系出处（76.8%）；Bauhaus-Archiv 数据库与 MoMA 1938 图录对应证据较薄弱的「国际传播」环节。
6. **工作室体系与空间导航**：8 个工作室把人物、课程、作品与产业公司连接成教学—实践网络；魏玛—德绍—柏林—芝加哥—黑山通过「所在地」「发生于」「流散/传播」成为可筛选路径。

## 证据层与方法论

`data/evidence.csv` 是参照知识蒸馏系统「有值必有证据」原则建立的精简证据层：为 69 条核心关系逐条登记 9 列（evidence_id / ku_id / field / source_id / source_span / original_quote / claim_scope / independence_group / accessed_date），其中 `original_quote` 为**逐字引文**，已由脚本回查对应语料页校验（校验失败 0 条）。`claim_scope` 分 `basic_fact` / `bibliographic_fact` / `source_claim` 三级，`independence_group` 按来源分组（同书不同章不算独立第二来源）。`data/evidence_map.csv` 记录 `relation_id ↔ evidence_id` 映射。这是覆盖核心关系的精简实现，其余关系仍以关系表 `src` 字段标注出处。

方法论上遵循两条契约：① **Agent 做语义，脚本做机械**——类型判定、关系方向、证据是否支持陈述、置信度高低由 Agent／人判断，悬空引用、出处合法性、槽位域值、统计口径、图谱渲染由脚本校验，机器通过不等于语义正确；② **置信度派生而非填报**——按证据可回访性与独立性从陈述→字段→知识元逐级推导，取最低值，不以来源数量机械换算。报告 §2.2、§3.1、§4.3 分别对上述契约、证据层与五层知识发现（KU→Topic→Theme→Dimension→Domain）作了说明。

## 待补文献（不计入当前统计）

`docs/文献补缺清单.md` 与 `data/sources_wishlist.csv` 记录 13 项经核实的待获取文献（5 项有正规 DOI、8 项专著用 ISBN / 图书馆索引号，另列 4 条书评 DOI 仅作线索）。这批文献的**全文尚未入库**，因此不参与上方 39 项来源 / 225 知识元 / 362 关系的统计，也不生成史实断言；拿到全文并核验后再按清单内的入库步骤并入主来源表，并同步更新报告与论文的数字。清单按「可操作性 + 对评分的提升」分四档排序：P0 为可立即获取的两项（仓库已有的李军毓论文解析 JSON `Li_Junyu_Bauhaus_to_Black_Mountain_OCR.json`、T'ai Smith 全文开放文章 `10.47761/494a02f6.0be1e3b1`）；P1 五项直指论文自陈的两处薄弱环节——性别盲区证据不足（Rössler & Blümm 量化论文 `10.5040/9781501344817.ch-001`）与国际传播证据密度低（Kentgens-Craig 美国接受史、Powers 英国线）；P2 / P3 为理论与拓展性补充。排序变化时 `W01—W13` 稳定编号不变。

## 伦理与隐私

本仓库不包含任何 API Key 或凭据。语料来自课程指定教材，仅用于课程学习；引用出处已标注至章节页码级。扩展著录来源的获取地址均为机构官网、开放档案与图书馆索引等合法渠道，未使用绕授权分发的镜像站点。

---

*生成方式：MinerU 解析 + AI 辅助抽取与书目线索汇总 + 人工核验纠偏（v1.4 第四轮孤岛桥接与框架完善）*
