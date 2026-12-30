---
name: t-pr
description: 创建 GitHub PR（或复用当前分支已有 open PR），监听 PR 的 CI 完结，读取并逐条评估 Codex、CodeRabbit 等 reviewer/bot 的 comment 意见，按需修复重推并复验，最终合并 PR、切回 main 并删除本地多余分支。仅负责 PR 生命周期；代码注释清理、本地 CI、commit 与 push 请先使用 t-push。
argument-hint: "[--base <branch>]"
allowed-tools:
  - Bash
  - Read
  - Edit
  - Glob
  - Grep
  - AskUserQuestion
---

# PR 创建、评审闭环与合并收口

不向 `.git/` 或工作区写入持久化状态文件；所有进度、恢复点与重跑行为均由本地 git 状态与 GitHub 远端 PR 状态推导。

## 前置检查

1. 确认 `origin` 为 GitHub、`gh` 可用且已认证（`gh auth status`）；不满足则报告原因与手动操作指引后停止。
2. 确认当前工作区干净（`git status --short` 为空）；若存在未提交变更，提示先运行 `/t-tool t-push` 或手动整理后停止。
3. 确认当前不在 `main` / 目标 base 分支（默认 `main`，可通过 `--base <branch>` 指定）且不是 detached HEAD；否则停止并提示先切到功能分支。
4. 确认当前分支已推送到远端且远端包含当前 HEAD（无 upstream 或本地领先时，提示先运行 `/t-tool t-push` 后停止；严禁在本 skill 中强推）。

## 执行流程

### 1. 创建或复用 PR

先检查当前分支是否已有 open PR：

```bash
gh pr view --json number,url,state,isDraft,mergeable,mergeStateStatus,headRefName,baseRefName
```

- **已存在 open PR**：直接复用该 PR，进入下一步（支持中断恢复与重复执行）。
- **不存在 open PR**：基于 `git log <base>..HEAD --oneline` 与 `git diff <base>...HEAD` 生成简洁准确的标题（优先 Conventional Commits，≤72 字符）和正文（概述改动与验证结果，不虚构未执行的检查），执行：
  ```bash
  gh pr create --base <base> --title "<title>" --body "<body>"
  ```
  记录返回的 PR 编号与 URL。

### 2. 监听 PR CI 完结

push 或新建 PR 后可能有秒级注册延迟，未见 check/run 时每 15–30s 重试，最多 ~2 分钟：

```bash
gh pr checks <number> --json name,state,bucket,workflow,link
gh run list --branch <head-branch> --event pull_request --limit 10 --json databaseId,workflowName,status,conclusion,headSha,url
```

- 核对 `headSha` 与当前本地 HEAD 一致，避免把旧提交结果误当成当前结果。
- 等待窗口内无任何 GitHub Actions CI 启动时，说明无 PR CI 后直接进入「读取并评估 Comment 意见」。
- 有 CI 启动时等待全部结束（上限 60 分钟）：优先后台执行 `gh pr checks <number> --watch --interval 30` 或 `gh run watch <run-id> --exit-status --interval 30`（或以 ≥60s 间隔轮询）。
  - **任一失败 / 取消**：报告 PR URL、失败 check/run URL 及关键日志（`gh run view <run-id> --log-failed`），交回修复闭环；**不得合并**。
  - **需审批或超时**：报告当前状态、PR URL 与手动命令（`gh pr checks <number> --watch` / `gh run watch <run-id>`）交回用户；**不得合并**。

### 3. 读取并评估 Comment 意见

CI 完结后，收集 PR 的全部三类反馈（避免遗漏行内评审或 bot 评论）；若 Codex、CodeRabbit 等 bot 仍显示审查中（如 pending check 或刚发起的占位评论），按 30–60s 间隔短暂等待其完成（上限 ~10 分钟），超时则说明状态并由用户决定是否继续等待或忽略。

```bash
gh api repos/<owner>/<repo>/pulls/<number>/comments --paginate
gh api repos/<owner>/<repo>/pulls/<number>/reviews --paginate
gh api repos/<owner>/<repo>/issues/<number>/comments --paginate
```

- 重点识别来自 **Codex**（如账号含 `codex`）、**CodeRabbit**（如账号含 `coderabbit`）以及其他 reviewer / bot 的实质性意见；忽略纯摘要、欢迎语或状态通知噪音。
- 对每条未处理的实质性意见，结合实际代码与项目约束独立核实，给出明确结论：
  - **采纳并修改**：指认确实存在的缺陷、边界风险、安全问题或明显可维护性改进。
  - **不采纳**：基于代码事实说明不成立、过度设计或违背项目约束的具体理由（禁止盲从 bot 意见）。
  - **需用户裁决**：涉及产品语义、范围取舍、破坏性变更或存在明显权衡分歧。
- 输出精简评估表（来源、位置、意见摘要、结论与理由）。

**处理分支**：
- 若存在**需用户裁决**项：暂停合并，向用户展示意见摘要、影响与可选方案，等待裁决后再继续。
- 若存在**采纳并修改**项：
  1. 在当前 PR 分支做最小必要修改。
  2. 完成修复后通过 `/t-tool t-push`（或按项目要求完成注释清理、本地 CI、commit 与 push）推送新 commit。
  3. **推送新 HEAD 后，必须回到第 2 步重新监听 CI 并复核新 HEAD 对应的 comment**，不得沿用旧 HEAD 的通过状态。
- 所有实质性意见均已处理（或有充分理由不采纳）且无未裁决项时，进入合并收口。

### 4. 合并 PR 并清理本地分支

1. **合并前复核**：
   ```bash
   gh pr view <number> --json state,isDraft,mergeable,mergeStateStatus,headRefName,baseRefName
   ```
   确认 PR 非 draft、无冲突、CI 无失败且未被分支保护阻塞（**严禁** `--admin` 等绕过保护参数）。不满足则停止合并，报告原因与 PR URL 交回用户。
2. **执行合并**：
   ```bash
   gh pr merge <number> --squash --delete-branch
   ```
   按仓库配置禁止 squash 或合并失败时停止并报告，不擅自改用其他策略或绕过保护。复核 `gh pr view <number> --json state` 为 `MERGED`。
3. **切回 `main` 并同步**（若 `--base` 为其他分支则切回对应 base 分支）：
   确认工作区干净后执行：
   ```bash
   git checkout main && git pull --ff-only
   ```
   快进失败或有未提交变更则停止并报告。
4. **删除本地多余分支**：
   - 删除本次 PR 旧分支（严禁删除 `main` / base 分支）：优先 `git branch -d <pr-branch>`；因 squash 合并导致 `-d` 拒绝且已复核 PR 为 `MERGED` 时改用 `git branch -D <pr-branch>`。
   - 若本地存在其他已合并或远端已删除的多余分支，先列出分支名与状态供用户确认，**未经确认不得批量删除其他分支**。
5. **汇报收口**：输出 PR URL、合并结果、comment 处理摘要（采纳 / 不采纳及理由）、已删除分支与当前 `main` 状态。

## 失败处理与恢复

| 状态 / 失败场景 | 恢复动作 |
| --- | --- |
| `origin` 非 GitHub / `gh` 不可用或未认证 | 停止并报告原因与手动命令，不影响已推送代码 |
| 当前在 `main` / detached HEAD / 工作区脏 / 分支未推送 | 停止并指引先切分支或运行 `/t-tool t-push` |
| PR GitHub Actions CI 失败 / 取消 | 报告失败 run/check 与日志摘要，禁止合并；修复并通过 `/t-tool t-push` 推送后重跑 `/t-tool t-pr` |
| PR CI 超时 / 需审批 | 报告 PR URL 与手动查看/等待命令，禁止合并 |
| Review bot（Codex / CodeRabbit 等）提出需修改意见 | 修复并经 `/t-tool t-push` 推送后重新执行第 2–3 步复验 |
| Review 意见存在产品/范围取舍或分歧 | 暂停并交用户裁决后再继续 |
| PR 不可合并（draft / 冲突 / 分支保护阻塞） | 停止合并，严禁 `--admin` 绕过；报告原因与 PR URL 交回用户 |
| PR 已合并但切回 `main`、快进或删分支失败 | 报告当前分支与远端合并状态，由用户处理工作区或冲突后手动切回 `main` 并清理旧分支 |
