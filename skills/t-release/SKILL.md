---
name: t-release
description: Bump project version, create git tag, push release commit, then monitor the tag-triggered release to completion and curate the English GitHub Release notes (user-confirmed before publishing).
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

# 版本发布

两段式发布：① 调用发布脚本完成版本递增、release commit 与 tag 推送；② 监控 tag 触发的发布流水线至 GitHub Release 创建，再收口英文 release notes（无 tag 发布流水线的项目在监控门禁判定后正常结束）。

**版本格式**：支持正式版 `X.Y.Z` 和候选版 `X.Y.Z-rc`、`X.Y.Z-rc.N`，各数字段不带多余前导零。输入可带 `v`，版本文件去掉前缀，git tag 固定加 `v`，全程保留候选后缀。自动推荐和下方 notes 区间以上一正式版为基线。不写任何本地状态文件，进度、恢复点与重跑行为均由 GitHub 远端状态推导。

## 1. 执行发布脚本

优先项目脚本，缺失时回退插件脚本（严禁手工拼接 release 命令）：

```bash
# 仓库根存在 scripts/release.py：
python scripts/release.py [版本号]
# 否则回退插件脚本：
uv run ${T_TOOLS_ROOT}/scripts/release.py [版本号]
```

- 未提供版本号时先无参运行脚本从错误输出获取推荐版本，经用户确认后再带版本号执行。
- 脚本统一校验 `main` 分支、干净工作区、远端可达与 tag 不冲突，更新版本文件清单并运行验证，创建 `chore: bump version to <版本号>` 与 `v<版本号>` 并推送。
- **重入恢复**：若报目标 tag 冲突（先前已发布，如监控超时或收口失败后重跑），跳过脚本不重复 bump，直接进入阶段 2（命中已完成 run 与 release 后仅重做收口）。

## 2. 发布完成监控

前置条件：tag 已推送（脚本输出 `created locally` 时跳过本节与阶段 3）、`origin` 为 GitHub、`gh` 可用且已认证；任一不满足则说明原因并结束（不影响已完成的发布）。

1. 定位 tag 触发的 run（秒级注册延迟时每 15–30s 重试，最多 ~2 分钟）：
   ```bash
   gh run list --branch v<版本号> --limit 10 --json databaseId,workflowName,status,conclusion
   ```
2. 等待未完成 run 结束（总上限 60 分钟）：后台执行 `gh run watch <run-id> --exit-status --interval 30`，或以 ≥60s 间隔轮询 `gh run view <run-id> --json status,conclusion`。
3. **完成门禁**：全部 run 结束后运行 `gh release view v<版本号> --json name,url,body`：
   - 成功 → 进入阶段 3（若存在失败 run 须在报告提及，不阻塞收口）。
   - 失败 → 无 run 表示项目无 tag 发布流水线，报告后正常结束；有 run 表示 release 未创建，run 失败按失败表处理，均不进入阶段 3。

## 3. Release Notes 收口

1. 读取 `${T_TOOLS_ROOT}/protocols/release-notes-contract.md` 起草英文 notes，并按 [humanizer.md](${T_TOOLS_ROOT}/skills/t-doc/references/humanizer.md)（上游 humanizer v5.0.2 逐字副本）去除 AI 味（用户指定文风与既有 release notes 文风优先）。
2. 提取变更区间 commit（首次发布无上一 tag 时覆盖全部 commit）：
   ```bash
   git tag --sort=-v:refname --merged "v<版本号>^" | grep -E '^v[0-9]+\.[0-9]+\.[0-9]+$' | head -n 1
   git log <上一tag>..v<版本号> --oneline --no-merges
   ```
3. 草稿写入 `log/release-notes-v<版本号>.md`，按 `humanizer.md` 自查后全文展示给用户确认；有修改意见则更新草稿并再次确认。
4. 确认后发布：
   ```bash
   gh release edit v<版本号> --notes-file log/release-notes-v<版本号>.md
   ```
   成功条件：退出码 `0` 且 `gh release view v<版本号> --json body` 与草稿一致。重复执行时重起草、重确认并覆盖更新。

## 失败处理与禁区

| 场景 | 处置 |
| --- | --- |
| 脚本失败 | 按报错处理；验证失败不建 commit/tag；推送失败报告本地状态与手动推送命令 |
| Run 失败 | 报告 run URL 与失败 job，禁止改写/创建 release；给出 `gh run rerun --failed <run-id>`，成功后重走监控门禁 |
| 监控超时（60 分钟） | 报告 run URL 与 `gh run watch <run-id>` 交回用户；完成后可单独重跑收口 |
| `release edit` 失败 / `gh` 不可用或未认证 | 保留草稿并给手动 `gh release edit` / 跳过监控与收口并给手动命令清单 |

**Forbidden**：绕过发布脚本手工发布；创建/推送无 `v` 前缀的 release tag；`--force` 推送；发布未完成（run 失败或 release 不存在）时改写/创建 release；未经用户确认执行 `gh release edit`。
