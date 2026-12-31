---
name: t-pr
description: 从本地变更到 GitHub PR 合并。先切到功能分支，调用 t-push 完成注释清理、本地 CI、commit 和 push，再创建或复用 PR、监听 CI、评估评审意见并按需修复重推，合并后切回 base 并清理分支。仅提交推送时使用 t-push。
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

不额外写入工作流进度文件；所有进度、恢复点与重跑行为均由本地 git 状态与 GitHub 远端 PR 状态推导。

## 前置检查

1. 确认 `origin` 为 GitHub、`gh` 可用且已认证（`gh auth status`）；不满足则报告原因与手动操作指引后停止。
2. 解析 `--base`（默认 `main`），用 `git fetch --no-tags origin refs/heads/<base>` 确认目标存在，记下 `FETCH_HEAD` 的提交 ID 为 `<base-sha>`。读取 `git branch --show-current`、`git status --short` 和 `git log <base-sha>..HEAD --oneline`。工作区干净且没有待合入提交时直接结束。

## 执行流程

### 0. 切到功能分支并执行 t-push

1. **先确定 PR 分支**。在 `main`、目标 base 或 detached HEAD 时，根据本次变更选取本地和 origin 均未占用的分支名，执行 `git switch --no-track -c <branch>`，保留当前 HEAD 和未提交变更。已在功能分支时复用当前分支（含重跑）。切换失败或无法确认分支时停止，禁止在 main / base 上提交或推送。
2. **确认推送目标**。读取 `branch.<branch>.remote` 和 `branch.<branch>.merge`。用 `git ls-remote --exit-code origin refs/heads/<branch>` 查询远端，仅退出码 2 表示分支不存在。两者均缺失且 origin 同名分支不存在时，只配置本地跟踪目标：
   ```bash
   git config --local "branch.<branch>.remote" origin &&
   git config --local "branch.<branch>.merge" "refs/heads/<branch>"
   ```
   已配置时核对目标为 `origin` 的同名分支。配置不完整、目标不符、无跟踪关系却已有同名远端分支或查询失败时停止并报告，交用户确认目标。不得覆盖已有配置或提前 push。
3. **完整执行 `/t-tool t-push`**。读取并遵循 `${T_TOOLS_ROOT}/skills/t-push/SKILL.md`，由其负责注释清理、本地 CI、commit、push 和失败恢复。工作区干净时仍由它确认或补推 HEAD，不创建空提交。失败或中断时留在当前分支，禁止进入 PR 步骤。
4. **推送后核验**。仅当工作区干净、仍在选定分支且 `git ls-remote --exit-code origin refs/heads/<branch>` 返回的提交 ID 与 `git rev-parse HEAD` 一致时继续。否则停止并报告差异，禁止强推。

### 1. 创建或复用 PR

先检查当前分支是否已有 open PR，已有 PR 的目标与指定 base 不一致时停止并交用户确认：

```bash
gh pr view --json number,url,state,isDraft,mergeable,mergeStateStatus,headRefName,baseRefName
```

- **已存在 open PR**：直接复用该 PR，进入下一步（支持中断恢复与重复执行）。
- **不存在 open PR**：基于 `git log <base-sha>..HEAD --oneline` 与 `git diff <base-sha>...HEAD` 生成简洁准确的标题（优先 Conventional Commits，≤72 字符）和正文（概述改动与验证结果，不虚构未执行的检查），执行：
  ```bash
  gh pr create --base <base> --head <branch> --title "<title>" --body "<body>"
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
  2. 完成修复后复用第 0 步的目标检查、`/t-tool t-push` 和推送后核验。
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
| base 查询、切分支或跟踪配置失败 | 报告当前分支和失败原因，修正后重跑，复用已建功能分支 |
| `t-push` 失败或中断 | 按其恢复规则在原分支续跑，成功后从推送后核验继续 |
| 推送后核验失败 | 核对工作区与远端差异，整合后在原分支重跑 `/t-tool t-pr` |
| PR GitHub Actions CI 失败 / 取消 | 报告失败 run/check 与日志摘要，禁止合并；修复并通过 `/t-tool t-push` 推送后重跑 `/t-tool t-pr` |
| PR CI 超时 / 需审批 | 报告 PR URL 与手动查看/等待命令，禁止合并 |
| Review bot（Codex / CodeRabbit 等）提出需修改意见 | 修复并经 `/t-tool t-push` 推送后重新执行第 2–3 步复验 |
| Review 意见存在产品/范围取舍或分歧 | 暂停并交用户裁决后再继续 |
| PR 不可合并（draft / 冲突 / 分支保护阻塞） | 停止合并，严禁 `--admin` 绕过；报告原因与 PR URL 交回用户 |
| PR 已合并但切回 `main`、快进或删分支失败 | 报告当前分支与远端合并状态，由用户处理工作区或冲突后手动切回 `main` 并清理旧分支 |
