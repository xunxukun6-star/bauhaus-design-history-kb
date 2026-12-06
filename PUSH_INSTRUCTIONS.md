# 仓库状态与交付说明（v1.5 · 2026-12-06 核对线上实际状态）

**本文件与仓库内容均不含任何 API Key 或敏感信息。**

## 一、当前线上状态（已全部推送完成）

远程仓库 `https://github.com/xunxukun6-star/bauhaus-design-history-kb` 已完成全部推送，本地与远程 `main` 分支 HEAD 一致，工作区干净。仓库包含完整目录结构（非扁平文件），共 50 个受版本控制文件：

```
根目录：README.md、PUSH_INSTRUCTIONS.md、.gitignore、index.html
        3 个 MinerU OCR 原始解析 JSON（用户上传的原始资料，见第五节）
data/   8 个数据与证据文件（knowledge_base.json、entities/relations/sources/
        evidence/evidence_map/sources_wishlist.csv、stats.json）
scripts/ 10 个构建与审计脚本
corpus/ 11 章教材解析语料（txt）
figures/ 5 张静态知识图谱（PNG，含师承完整支线版）
docs/   report.md、paper.md、2 份 Word、文献补缺清单.md、figures/（4 张预览图）
```

数据规模：**225 知识元 / 362 关系 / 39 项分层来源 / 10 类实体 / 17 类关系 / 0 孤立节点 / 单一连通分量**。

## 二、两项作业交付物

| 作业 | Word 成品 | Markdown 源稿 |
|---|---|---|
| 任务一《设计史论知识库建设报告》（40 分） | `docs/设计史论知识库建设报告.docx` | `docs/report.md` |
| 任务二《专题史论论文》（60 分） | `docs/Task2_Paper.docx` | `docs/paper.md` |

辅助材料：`data/` 全部数据表、`docs/figures/` 与 `figures/` 图谱、根目录 `index.html` 交互图谱、`docs/文献补缺清单.md`（13 项待补文献，按 P0—P3 排序）。

## 三、动态知识元链接

根目录 `index.html` 为单文件、零依赖的交互式知识图谱，内嵌全部 225 知识元 / 362 关系 / 39 来源，双击即可离线打开，功能与在线版一致。支持主题模块、历史时期、地域、全局力导向四种布局，以及多维筛选、跨区连接、关系追踪与出处查验。

在线地址（需在仓库 Settings → Pages → Build and deployment 选择 `Deploy from a branch` → 分支 `main` → 目录 `/ (root)` → Save）：

```
https://xunxukun6-star.github.io/bauhaus-design-history-kb/
```

## 四、复现方法

完整复现步骤（语料提取 → 建库 → 静态图 → 交互图 → Word）见 `README.md`「复现方法」一节。核心命令：

```bash
python scripts/build_kb.py
python scripts/visualize.py
python scripts/build_interactive.py
python scripts/build_report.py docs/report.md docs/设计史论知识库建设报告.docx
python scripts/build_report.py docs/paper.md docs/Task2_Paper.docx
python scripts/audit_kb.py    # 悬空引用/无效出处/槽位违规/重复关系全量审计
```

## 五、根目录 3 个 JSON 的说明

以下 3 个文件是用户通过网页上传的 MinerU OCR 原始解析产物，作为原始资料保留，未参与 225/362/39 的统计口径：

- `Li_Junyu_Bauhaus_to_Black_Mountain_OCR.json` —— 李军毓《从包豪斯到黑山：安妮·阿尔伯斯的纤维艺术研究》博士论文解析件，`docs/文献补缺清单.md` 列为待补文献 W13（P0），核验后可补著录；
- `Bauhaus_1919-1928_MoMA1938_OCR.json` —— MoMA 1938 年展览图录《Bauhaus 1919—1928》解析件（对应来源 P08）；
- `Lilly_Reich_Designer_and_Architect_OCR.json` —— McQuaid 专著《Lilly Reich: Designer and Architect》解析件（对应来源 S06）。

*文件名已由网页上传时的中文长名（含 `#`、全角冒号、多余空格与逗号）统一改为规范英文名，便于跨平台引用；内容为原始 OCR 产物，未作改动。*

## 六、线上核对清单

打开 https://github.com/xunxukun6-star/bauhaus-design-history-kb ，确认：

- [x] `data/`、`scripts/`、`figures/`、`docs/`、`corpus/` 五个目录齐全
- [x] `data/knowledge_base.json` 可打开（225 / 362 / 39 / 0 孤立节点）
- [x] `data/entities.csv` 含 `module`、`period`、`region` 三个导航字段
- [x] `data/sources.csv` 有 39 行数据 + `access`、`status` 两列
- [x] `docs/设计史论知识库建设报告.docx`、`docs/Task2_Paper.docx` 可下载
- [x] `figures/` 下 5 张 PNG 与 `docs/figures/` 下 4 张预览图内容一致（v1.4 新版）
- [x] `docs/report.md` 与 `docs/paper.md` 数字为 225 / 362 / 39
- [x] 根目录 `index.html` 存在且可打开，四种布局可切换
- [x] 报告中的仓库链接可访问且内容完整

*说明：本文件已按线上实际状态更新，取代此前 v1.3 的"推送前"历史快照。*
