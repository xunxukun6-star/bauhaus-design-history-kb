# GitHub 推送说明（v1.1 · 2026-12-03 晚核对线上实际状态）

**本文件与仓库内容均不含任何 API Key 或敏感信息。**

## 一、线上实际状态（重要变更）

远程仓库 `https://github.com/xunxukun6-star/bauhaus-design-history-kb` **已不是空仓库**，现有 3 次提交：

| 提交 | 内容 |
|---|---|
| `04a5f2f` Initial commit | 建仓时的 README |
| `d67cce8` / `b0c8268` Add files via upload | 网页上传的 6 个根文件 |

根目录现有文件（**均为扁平文件，无任何子目录**）：

```
README.md                                   （仅一行标题）
report.md                                   （旧版：169 知识元 / 188 关系 / 23 项来源）
paper.md                                    （旧版）
# 中文论文题目：从包豪斯到黑山安妮·阿尔伯斯的纤维艺 术研究.json
Bauhaus, 1919-1928.json
Lilly Reich designer and architect.json
```

**问题**：报告 4.1 节写的仓库链接虽可打开，但仓库内没有 `data/`、`scripts/`、`figures/`、`docs/`、`corpus/`，报告引用的 `data/sources.csv`、3 张图谱 PNG、两份 Word 在线上都不存在；且 `report.md` 仍是旧数字，与提交的 Word 报告（173 / 196 / 39）不一致。模块 1「来源明晰」与模块 4「量化成果与图谱可视化」的证据链因此无法在仓库中自证。

## 二、本地状态

- 路径 `D:/copy/文件/2026-12-02-22-49-10/bauhaus_kb`，`origin` 已配置，分支 `main`，工作区干净。
- 本地 **5 次提交**（HEAD `d697679`），34 个文件，完整结构：`data/`（5）、`scripts/`（7）、`corpus/`（11）、`figures/`（4）、`docs/`（4）+ README、.gitignore、本说明。
- 数据规模：173 知识元 / 196 关系 / 39 项分层来源 / 4 张图谱 / 2 份 Word。
- 本地与远程是**两条无关历史**（unrelated histories），`git push` 直接执行会被 `non-fast-forward` 拒绝。

## 三、正确的推送命令（三行，保留你已上传的 3 个 JSON）

在**你自己的终端**（PowerShell / Git Bash，非本对话环境）执行：

```bash
cd "D:/copy/文件/2026-12-02-22-49-10/bauhaus_kb"
git fetch origin
git merge origin/main --allow-unrelated-histories -X ours -m "merge: integrate existing web uploads with local v1.1 KB"
git push -u origin main
```

说明：

- `-X ours` 让同名文件（README.md / report.md / paper.md）以**本地 v1.1 版本**为准，覆盖线上旧版；你上传的 3 个 JSON 因本地无同名文件会被**完整保留**，不会丢失。
- 若提示认证失败，先跑 `gh auth login`，或在弹出的登录窗口用 GitHub 账号 / Personal Access Token 认证。
- 若你**不需要**那 3 个 JSON、希望仓库完全等于本地结构，可改用更干脆的两行（会覆盖远程历史，请先确认那 3 个文件确实不要了）：
  ```bash
  git push -u origin main --force-with-lease
  ```
- 本环境禁止 git 网络出站（已两次被安全策略拦截），且 GitHub 连接器当前为关闭状态，所以这一步需要你在自己终端完成。若在对话左下角「+」菜单启用 GitHub 连接器，我可以在你推完后代为逐项核对线上文件。

## 四、推送后验证清单

打开 https://github.com/xunxukun6-star/bauhaus-design-history-kb ，确认：

- [ ] 根目录出现 `data/`、`scripts/`、`figures/`、`docs/`、`corpus/` 五个目录
- [ ] `data/knowledge_base.json` 可打开（173 知识元 / 196 关系 / 39 来源）
- [ ] `data/sources.csv` 有 39 行数据 + `access`、`status` 两列
- [ ] `docs/设计史论知识库建设报告.docx`、`docs/专题史论论文.docx` 可下载
- [ ] `figures/` 下 4 张 PNG 可见
- [ ] 根目录 `report.md` 已更新为 173 / 196 / 39
- [ ] 任务一报告中的仓库链接可访问且内容完整

推完告诉我一声，我会逐项核对线上与本地是否一致。
