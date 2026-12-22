---
name: t-release
description: Bump the project version, create and push the release commit and git tag, monitor the tag-triggered release pipeline to completion, and curate the English GitHub Release notes after user confirmation. Use when the user asks to release, publish, or finalize a version, or to write release notes. Routine commit and push without a version bump belongs to t-push.
argument-hint: "[版本号]"
allowed-tools:
  - Read
  - Edit
  - Glob
  - Grep
  - Bash
  - Write
  - AskUserQuestion
---

# 版本发布（Release）

发布分两段：先运行发布脚本更新版本文件、创建 release commit 和 git tag 并推送；tag 推送成功后监控 tag 触发的发布流水线直到 GitHub Release 创建完成，再收口英文**发布说明（Release Notes）**（面向单个版本使用者的变更摘要，区别于覆盖全部历史的变更日志）。无发布流水线的项目在监控阶段判定后正常结束。

**语义化版本（Semantic Versioning，SemVer）**：`MAJOR.MINOR.PATCH`，按兼容性递增。版本文件写入纯版本号 `X.Y.Z`（如 `0.2.0`、`1.0.0`），最终 git tag 必须使用 `vX.Y.Z` 格式。用户输入 `0.2.0` 或 `v0.2.0` 时，都按版本号 `0.2.0` 发布，并创建 tag `v0.2.0`。

## 执行流程

使用发布脚本，不手工拼接 release 命令。优先用项目自带的脚本，仓库没有才用插件的：

1. 仓库根目录存在 `scripts/release.py` → 用项目脚本：
   ```bash
   python scripts/release.py [版本号]
   ```
2. 没有项目脚本 → 用插件脚本：
   ```bash
   uv run ${T_TOOLS_ROOT}/scripts/release.py [版本号]
   ```

如果用户未提供版本号，先不带参数运行脚本获取推荐版本（在报错输出里），用户确认后再带版本号执行。

两个脚本接口一致，都负责：

- 检查 `main` 分支、干净工作区、远程可访问、tag 不冲突。
- 更新各自清单内的版本文件（项目脚本以仓库实际为准）。
- 运行验证，创建 commit `chore: bump version to <版本号>`，创建并推送 tag `v<版本号>`。

脚本推送成功后进入发布完成监控。监控与收口不写任何本地状态文件：进度、恢复点和重复执行行为全部由 GitHub 远端状态推导（幂等（Idempotency）：同一操作重复执行与执行一次的结果相同），重跑时已完成的部分直接命中。

**断点恢复（Resume from Checkpoint）**：脚本因目标 tag 已存在报 tag 冲突时（该版本此前已发布过，例如监控超时或收口失败后重跑），跳过脚本不重复 bump，直接进入发布完成监控；监控立即命中已完成的 run 和 release 后只重做收口。

## 发布完成监控

前置条件：tag 已实际推送（脚本输出 `created locally` 时跳过本节及收口）、origin 为 GitHub 仓库、`gh` 可用且已认证。任一不满足时说明原因并结束，发布本身不受影响。

1. 定位 tag 触发的 run：
   ```bash
   gh run list --branch v<版本号> --limit 10 --json databaseId,workflowName,status,conclusion
   ```
   tag 推送后 run 注册有秒级延迟，查不到时以 15–30 秒间隔重试，最多约 2 分钟。
2. 等待每个未完成 run 结束（多架构构建可达数十分钟）：后台运行 `gh run watch <run-id> --exit-status --interval 30`，或以不低于 60 秒的间隔轮询 `gh run view <run-id> --json status,conclusion`；总上限 60 分钟。
3. 完成门禁：所有 run 结束后执行 `gh release view v<版本号> --json name,url,body`：
   - 成功 → 发布完成，进入收口；存在失败 run 时在结果报告中提及，不阻塞收口。
   - 失败 → 无 run 说明该项目没有 tag 发布流水线，报告后正常结束；有 run 时说明 release 未创建，run 失败的按失败处理给出重跑建议，两种情况都不进入收口。

## Release Notes 收口

发布完成门禁通过后执行：

1. 读取 `${T_TOOLS_ROOT}/protocols/release-notes-contract.md`，按契约起草本版本英文 notes；起草时按 [humanizer.md](${T_TOOLS_ROOT}/skills/t-doc/references/humanizer.md)（上游 humanizer v5.0.2 逐字副本）约束文风、去除 AI 写作痕迹，用户指定文风和已有 release notes 的既定文风优先于它。
2. 确定变更区间并取 commit：
   ```bash
   git tag --sort=-v:refname --merged "v<版本号>^" | grep -E '^v[0-9]+\.[0-9]+\.[0-9]+$' | head -n 1
   git log <上一tag>..v<版本号> --oneline --no-merges
   ```
   无上一 tag（首次发布）时区间覆盖全部 commit。
3. 草稿写入 `log/release-notes-v<版本号>.md`，按 humanizer.md 的编辑检查流程自查后全文展示给用户确认；用户提出修改时更新草稿后再次确认。
4. 确认后执行：
   ```bash
   gh release edit v<版本号> --notes-file log/release-notes-v<版本号>.md
   ```
   成功条件：命令退出 0，且 `gh release view v<版本号> --json body` 与草稿一致。

重复执行：重跑收口会重新起草并再次走用户确认，确认后覆盖更新 release 内容。

## 失败处理（Failure Handling）

- 脚本失败：按脚本错误输出处理；验证失败时不创建 commit/tag；推送失败时提示本地 commit/tag 状态和手动推送命令。
- run 失败：报告 run URL 和失败 job；release 内容不得改写或创建（发布流水线的 release 步骤在失败时不会执行）。给出 `gh run rerun --failed <run-id>`，用户重跑成功后重新走监控门禁再收口。
- 监控超时（60 分钟）：报告 run URL 和手动命令 `gh run watch <run-id>`，交回用户；用户确认流水线完成后可单独重跑收口。
- release edit 失败：保留草稿文件并给出对应的手动 `gh release edit` 命令。
- `gh` 不可用或未认证：跳过监控与收口并说明，给出手动命令清单。

## 禁止事项（Prohibitions）

- 绕过上述发布脚本手工执行发布。
- 创建或推送不带 `v` 前缀的 release tag。
- 使用 `--force` 推送。
- 发布未完成（run 失败或 release 不存在）时改写或创建 release 内容。
- 未经用户确认执行 `gh release edit`。
