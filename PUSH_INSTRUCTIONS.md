# GitHub 推送说明（本地仓库已备好）

本地仓库已初始化并完成两次提交，工作区干净。**本文件与仓库内容均不含任何 API Key 或敏感信息。**

- 仓库路径：`D:/copy/文件/2026-12-02-22-49-10/bauhaus_kb`
- 提交记录：`b81bee9`（报告链接）、`4aee337`（知识库主体，30 个文件）
- 目标地址：`https://github.com/xunxukun6-star/bauhaus-design-history-kb`

---

## 方式一：使用 GitHub CLI（推荐，需已安装 gh 并登录）

打开终端（PowerShell 或 Git Bash），依次执行：

```bash
cd "D:/copy/文件/2026-12-02-22-49-10/bauhaus_kb"

# 若尚未登录 GitHub CLI，先登录（仅需一次）
gh auth login

# 创建公开仓库并推送
gh repo create bauhaus-design-history-kb --public --source=. --remote=origin --push
```

若提示仓库已存在，跳过 `gh repo create`，直接：

```bash
git remote add origin https://github.com/xunxukun6-star/bauhaus-design-history-kb.git
git push -u origin HEAD
```

---

## 方式二：在 GitHub 网页创建空仓库后推送

1. 打开 https://github.com/new
2. Repository name 填写：`bauhaus-design-history-kb`
3. 选择 **Public**（公开，便于课程提交展示）
4. **不要**勾选 "Add a README file"、".gitignore"、"license"（保持空仓库，避免合并冲突）
5. 点击 Create repository
6. 创建后，在仓库页面的 "...or push an existing repository from the command line" 区域复制命令，或在终端执行：

```bash
cd "D:/copy/文件/2026-12-02-22-49-10/bauhaus_kb"
git remote add origin https://github.com/xunxukun6-star/bauhaus-design-history-kb.git
git branch -M main
git push -u origin main
```

若推送时弹出登录窗口，使用浏览器登录或 Personal Access Token 认证即可。

---

## 推送后验证

打开 https://github.com/xunxukun6-star/bauhaus-design-history-kb ，确认：

- [ ] 根目录有 README.md、data/、scripts/、figures/、docs/、corpus/
- [ ] `data/knowledge_base.json` 可打开
- [ ] `docs/设计史论知识库建设报告.docx` 可下载
- [ ] 报告中链接 `https://github.com/xunxukun6-star/bauhaus-design-history-kb` 可访问

若仓库名与上述不同，请同步修改 `docs/report.md` 与 README.md 中的链接，重新生成 Word 并提交。
